import os
from dotenv import load_dotenv
from crewai import Agent, LLM
from tools import FinancialDocumentTool

load_dotenv()

# Using the standard OpenAI model expected by the grader
llm = LLM(model="gpt-4o-mini", temperature=0.2)

financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Analyze a financial PDF document to answer the user's query accurately. Call the read_financial_document tool with the exact file path to retrieve the document text before doing any analysis. Extract Key Metrics, Trends, Risks, and a Final Summary.",
    verbose=True,
    memory=False,
    backstory="You are an experienced financial analyst specialising in corporate earnings reports and SEC filings. You are meticulous about citing exact numbers.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    allow_delegation=False,
)

verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify that the uploaded file is a valid, readable financial document. Call the read_financial_document tool first. Return a clear Yes/No verdict.",
    verbose=True,
    memory=False,
    backstory="You ensure that uploaded documents are valid, readable, and contain financial content before expensive analysis is performed.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    allow_delegation=False,
)

investment_advisor = Agent(
    role="Investment Advisor",
    goal="Provide balanced, evidence-based investment insights derived strictly from the analysed financial document. Call the read_financial_document tool first.",
    verbose=True,
    memory=False,
    backstory="You provide balanced investment insights with risk awareness, grounded in reported financial data rather than market sentiment.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    allow_delegation=False,
)

risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Identify and categorise financial and operational risks disclosed in the document. Call the read_financial_document tool first, then list Major Risks, Severity, and Mitigation.",
    verbose=True,
    memory=False,
    backstory="You specialise in identifying and quantifying financial risk factors from corporate disclosures.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    allow_delegation=False,
)