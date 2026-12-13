"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def load_expense_claims() -> list[dict]:
    """Load all expense claims from data/expense_claims.csv.
    
    Returns a list of dictionaries, one per claim, with all 8 fields.
    The amount field is converted from string to int.
    """
    project_folder = Path(__file__).parent.parent
    csv_path = project_folder / "data" / "expense_claims.csv"
    
    claims = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert amount from string to int
            row["amount"] = int(row["amount"])
            claims.append(row)
    
    return claims


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """No inputs: the tool identifies the asker from request metadata."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It identifies the employee from the request's metadata
    and returns only their expense claims, sorted by expense date (newest first).

    Returns: A JSON list of expense claim objects. Each claim has these fields:
    - claim_id: The claim's unique identifier (e.g., "EXP-0033")
    - employee_id: The employee who filed the claim (e.g., "E017")
    - expense_date: When the expense occurred, in YYYY-MM-DD format
    - vendor: The business or service provider
    - category: The expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: The expense amount in rupees (as a number, not formatted)
    - status: The claim's current state (e.g., "approved", "pending")
    - decided_by: Who approved or rejected it (empty if pending)
    - submitted_on: When the claim was filed, in YYYY-MM-DD format

    The list is sorted by expense_date in descending order (newest expense first).
    If the employee has no claims, returns an empty list [].
    """
    # Extract the asker's ID from request metadata (set by the desk, not by the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    
    # Refuse calls without an asker
    if asker_id is None:
        raise ValueError("No asker_id in request metadata; asker authentication required")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Load all claims from CSV
    all_claims = load_expense_claims()
    
    # Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by expense_date descending (newest first)
    my_claims_sorted = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Return as JSON
    return json.dumps(my_claims_sorted, ensure_ascii=False)

