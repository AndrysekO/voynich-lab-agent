"""MCP server that lets an MCP client (e.g. Claude Code) run the tests.

Add it to Claude Code from the project folder:
    claude mcp add voynich-lab -- uv run --directory "$PWD" voynich-lab-mcp

stdout carries the MCP protocol, so nothing else may print there; logs go to stderr.
"""

import asyncio
import logging
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from pydantic import Field

from .jobs import Jobs, simple_test, table_test

server = MCPServer(
    "voynich-lab",
    instructions=(
        "Tests hypotheses about the Voynich manuscript. Call list_tests first. Report the "
        "verdict and numbers exactly as returned; never call the manuscript deciphered. If no "
        "test fits the hypothesis, say so instead of running a different one."
    ),
)
jobs = Jobs()


@server.tool()
def list_tests() -> dict:
    """List the available tests, what each one covers and how long it takes."""
    return {
        "tests": [
            {"tool": "start_simple_test", "takes": "about a minute",
             "covers": "Simple substitution: one glyph = one letter. Latin or Old Czech."},
            {"tool": "start_table_test", "takes": "5-15 minutes with default settings",
             "covers": "Naibbe-type table cipher: one word = one or two letters. "
                       "Latin with 3 tables only."},
        ],
        "not_covered": "Other languages, other numbers of tables, codes for whole words or "
                       "syllables, and anything about the pictures, dating or authorship.",
    }


@server.tool()
def start_simple_test(language: Literal["latin", "czech"]) -> dict:
    """Test whether the manuscript is this language in a simple substitution cipher.

    Returns a job_id at once. Call get_result with it.
    """
    return jobs.start(f"simple-{language}", lambda progress: simple_test(language, progress))


@server.tool()
def start_table_test(
    control_starts: Annotated[int, Field(ge=10, le=100)] = 20,
    starts: Annotated[int, Field(ge=10, le=200)] = 60,
) -> dict:
    """Test whether the manuscript is Latin in a table cipher with 3 tables.

    More starts per manuscript part lower the chance of missing a solution.
    Returns a job_id at once. Call get_result with it.
    """
    return jobs.start(f"table-latin-{control_starts}-{starts}",
                      lambda progress: table_test(control_starts, starts, progress))


@server.tool()
async def get_result(
    job_id: str, wait_seconds: Annotated[int, Field(ge=0, le=50)] = 45
) -> dict:
    """Get a test's status and result, waiting up to wait_seconds for it to finish.

    While the status is "queued" or "running", tell the user which step it is on
    and call this again.
    """
    for _ in range(wait_seconds):
        job = jobs.get(job_id)
        if job["status"] not in ("queued", "running"):
            return job
        await asyncio.sleep(1)
    return jobs.get(job_id)


def main():
    logging.basicConfig(level=logging.INFO)  # stderr
    server.run()


if __name__ == "__main__":
    main()