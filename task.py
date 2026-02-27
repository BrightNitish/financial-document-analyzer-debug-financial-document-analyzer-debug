from crewai import Task
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import FinancialDocumentTool

verification = Task(
    description="Call the read_financial_document tool with the exact path '{file_path}' to retrieve the document text. Verify if it contains valid financial terminology.",
    expected_output="Verification result: Valid: Yes / No - Justification: <one sentence>",
    agent=verifier,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

analyze_financial_document = Task(
    description="Call the read_financial_document tool with path '{file_path}'. User Query: {query}. Extract key financial metrics, identify trends, and summarize financial health.",
    expected_output="Markdown report with 'Key Metrics', 'Trends', 'Insights', and 'Financial Health Summary'.",
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

investment_analysis = Task(
    description="Call the read_financial_document tool with path '{file_path}'. Provide balanced investment insights (Bullish, Bearish, Neutral).",
    expected_output="Markdown sections: 'Bullish Factors', 'Bearish Factors', 'Neutral Summary'.",
    agent=investment_advisor,  # FIXED: Was financial_analyst
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

risk_assessment = Task(
    description="Call the read_financial_document tool with path '{file_path}'. Identify and categorise key risks disclosed.",
    expected_output="Markdown table containing: Risk, Category, Severity, Evidence, Mitigation Noted.",
    agent=risk_assessor,  # FIXED: Was financial_analyst
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)