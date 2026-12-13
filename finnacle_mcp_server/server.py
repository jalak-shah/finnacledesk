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


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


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

_CLAIMS_CSV = Path(__file__).parent.parent / "data" / "expense_claims.csv"


class GetMyExpenseClaimsInput(BaseModel):
    """No fields: the model has no way to name an employee."""

    model_config = {"extra": "forbid"}


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Return the expense claims filed by the employee who is asking. Takes no input.

    Call this tool with no arguments. The desk supplies the caller's identity automatically;
    the model must not pass an employee ID or any other argument.

    Returns a JSON array of the caller's expense claims, sorted newest first by expense_date.
    Each element has these fields:
      - claim_id: string, e.g. "EXP-0033"
      - employee_id: string, e.g. "E017"
      - expense_date: string, YYYY-MM-DD — the date the expense was incurred
      - vendor: string — name of the vendor or merchant
      - category: string, e.g. "meal", "local_conveyance", "client_entertainment"
      - amount: integer — amount in rupees, e.g. 4200
      - status: string, e.g. "pending" or "approved"
      - submitted_on: string, YYYY-MM-DD — the date the claim was filed

    Returns an empty array if the employee has no claims on record.
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request meta — cannot identify who is asking.")

    logger.info("get_my_expense_claims called by %s", asker_id)

    # Pydantic check: confirms the tool truly accepts no input fields.
    GetMyExpenseClaimsInput()

    with open(_CLAIMS_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    mine = [r for r in rows if r["employee_id"] == asker_id]
    mine.sort(key=lambda r: r["expense_date"], reverse=True)

    result = [
        {
            "claim_id": r["claim_id"],
            "employee_id": r["employee_id"],
            "expense_date": r["expense_date"],
            "vendor": r["vendor"],
            "category": r["category"],
            "amount": int(r["amount"]),
            "status": r["status"],
            "submitted_on": r["submitted_on"],
        }
        for r in mine
    ]

    return json.dumps(result, ensure_ascii=False)
