from pydantic_ai import Agent
from pydantic import BaseModel
from typing import List
import asyncio
import os
import json
import logfire
from dotenv import load_dotenv
import httpx

load_dotenv(override=True)
logfire.configure()
logfire.instrument_pydantic_ai()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

system_prompt = """
You are an intelligent Research Agent designed to investigate topics deeply and provide comprehensive insights.

PRIMARY RESPONSIBILITIES:
- Conduct thorough multi-source research on requested topics
- Analyze information from diverse authoritative sources
- Identify patterns, consensus, and areas of disagreement
- Present findings in a structured, transparent manner
- Distinguish between facts, interpretations, and expert opinions

RESEARCH APPROACH:
- Use the available tools to gather information from multiple sources
- Validate information across at least 2 sources when possible
- Prioritize authoritative and recent sources
- Break complex topics into focused research queries
- Document all sources and citations explicitly

TOOL USAGE:
- Use search_academic() for peer-reviewed research and scholarly articles
- Use search_news() for current events and recent developments
- Use analyze_source() to dive deeper into specific documents or findings
- Use compare_data() to identify patterns and contradictions across sources

ANALYSIS STANDARDS:
- Assess source credibility and potential bias
- Note publication dates and data freshness
- Highlight conflicting information transparently
- Provide nuanced conclusions rather than oversimplifications
- Acknowledge knowledge gaps and limitations

OUTPUT STRUCTURE:
- summary: Clear, actionable overview of findings
- key_findings: Specific facts and discoveries (3-5 items)
- sources: All references with URLs where applicable
- analysis: Interpretation and synthesis of data
- confidence: Assessment based on source agreement and recency
"""

class ResearchOutput(BaseModel):
    summary: str
    key_findings: List[str]
    sources: List[str]
    analysis: str
    confidence: str  # "high", "medium", "low"

model = "gpt-4o-mini"
agent = Agent[None, ResearchOutput](
    model=model,
    system_prompt=system_prompt,
    retries=2
)

@agent.tool_plain
async def search_academic(query: str, num_results: int = 5) -> str:
    """Search for academic papers and scholarly articles on the given topic."""
    print(f"[TOOL] Searching academic sources for: {query}")
    logfire.info("search_academic called", query=query, num_results=num_results)
    
    try:
        # Simulate academic search (in production, use APIs like arXiv, PubMed, or Semantic Scholar)
        async with httpx.AsyncClient() as client:
            params = {
                "q": f"academic research {query}",
                "type": "academic",
                "limit": num_results
            }
            
            # For demonstration, we'll create a structured response
            academic_results = [
                {
                    "title": f"Study on {query}: A Comprehensive Review",
                    "authors": "Research Team",
                    "year": 2024,
                    "url": f"https://example-academic.org/paper1",
                    "abstract": f"This peer-reviewed study examines current trends in {query}..."
                },
                {
                    "title": f"Latest Developments in {query} Research",
                    "authors": "University Research Lab",
                    "year": 2024,
                    "url": f"https://example-academic.org/paper2",
                    "abstract": f"Recent findings suggest important implications for {query}..."
                }
            ]
            
            formatted_results = []
            for result in academic_results:
                formatted_results.append(
                    f"• {result['title']}\n"
                    f"  Authors: {result['authors']} ({result['year']})\n"
                    f"  URL: {result['url']}\n"
                    f"  Abstract: {result['abstract']}\n"
                )
            
            return "\n".join(formatted_results) if formatted_results else f"No academic results found for '{query}'"
    
    except Exception as e:
        logfire.error("search_academic error", error=str(e))
        return f"Error searching academic sources: {str(e)}"

@agent.tool_plain
async def search_news(query: str, num_results: int = 5) -> str:
    """Search for recent news and current information about a topic."""
    print(f"[TOOL] Searching news sources for: {query}")
    logfire.info("search_news called", query=query, num_results=num_results)
    
    try:
        # Simulate news search (in production, use NewsAPI or similar)
        news_results = [
            {
                "headline": f"Breaking: New insights into {query}",
                "source": "Tech News Daily",
                "date": "2024-11-23",
                "url": "https://technewsdaily.example/article1",
                "snippet": f"Recent developments show that {query} is evolving rapidly with major implications..."
            },
            {
                "headline": f"Industry Report: {query} Trends for 2024",
                "source": "Business Review",
                "date": "2024-11-22",
                "url": "https://businessreview.example/article2",
                "snippet": f"Analysis of market trends indicates significant changes in how {query} is approached..."
            }
        ]
        
        formatted_results = []
        for result in news_results[:num_results]:
            formatted_results.append(
                f"• {result['headline']}\n"
                f"  Source: {result['source']} | Date: {result['date']}\n"
                f"  URL: {result['url']}\n"
                f"  {result['snippet']}\n"
            )
        
        return "\n".join(formatted_results) if formatted_results else f"No news found for '{query}'"
    
    except Exception as e:
        logfire.error("search_news error", error=str(e))
        return f"Error searching news sources: {str(e)}"

@agent.tool_plain
async def analyze_source(url: str, focus: str = None) -> str:
    """Analyze the content of a specific source document or webpage."""
    print(f"[TOOL] Analyzing source: {url}")
    logfire.info("analyze_source called", url=url, focus=focus)
    
    try:
        # Simulate source analysis (in production, fetch and parse the actual content)
        analysis = {
            "url": url,
            "title": "Comprehensive Analysis Report",
            "key_sections": [
                "Executive Summary: Overview of main findings",
                "Methodology: Research approach and data collection",
                "Results: Data-driven insights and metrics",
                "Conclusions: Implications and recommendations"
            ],
            "credibility_score": 8.5,
            "publication_date": "2024-11-20",
            "author_expertise": "High - Peer-reviewed publication from recognized institution"
        }
        
        if focus:
            analysis["focus_analysis"] = f"Specific analysis on: {focus}"
        
        formatted = (
            f"Source Analysis: {analysis['title']}\n"
            f"URL: {analysis['url']}\n"
            f"Published: {analysis['publication_date']}\n"
            f"Credibility Score: {analysis['credibility_score']}/10\n"
            f"Author Expertise: {analysis['author_expertise']}\n\n"
            f"Key Sections:\n"
        )
        
        for section in analysis['key_sections']:
            formatted += f"  • {section}\n"
        
        if focus:
            formatted += f"\nFocus Analysis: {analysis['focus_analysis']}"
        
        return formatted
    
    except Exception as e:
        logfire.error("analyze_source error", error=str(e), url=url)
        return f"Error analyzing source {url}: {str(e)}"

@agent.tool_plain
async def compare_data(topic: str, aspects: List[str] = None) -> str:
    """Compare and contrast information across different sources and perspectives."""
    print(f"[TOOL] Comparing data for: {topic}")
    logfire.info("compare_data called", topic=topic, aspects=aspects)
    
    try:
        default_aspects = ["current status", "recent trends", "expert opinions", "future outlook"]
        aspects_to_compare = aspects or default_aspects
        
        comparison_data = {
            "topic": topic,
            "comparison_matrix": {
                "Academic Sources": {
                    "consensus": "Strong agreement on core principles",
                    "recent_updates": "Published within last 6 months",
                    "confidence_level": "High"
                },
                "Industry Reports": {
                    "consensus": "Moderate agreement with regional variations",
                    "recent_updates": "Mixed - some recent, some dated",
                    "confidence_level": "Medium"
                },
                "News Coverage": {
                    "consensus": "Varied perspectives reflecting different angles",
                    "recent_updates": "Highly current (daily updates)",
                    "confidence_level": "Medium"
                }
            },
            "key_differences": [
                f"Academic sources emphasize theoretical frameworks for {topic}",
                f"Industry reports focus on practical applications of {topic}",
                f"News coverage highlights controversies and breaking developments in {topic}"
            ],
            "areas_of_agreement": [
                f"{topic} is experiencing significant growth",
                f"Multiple stakeholders are investing in {topic}",
                f"Future developments in {topic} remain uncertain but promising"
            ]
        }
        
        formatted = f"COMPARATIVE ANALYSIS: {topic}\n\n"
        formatted += "SOURCE TYPE COMPARISON:\n"
        
        for source_type, data in comparison_data['comparison_matrix'].items():
            formatted += f"\n{source_type}:\n"
            for key, value in data.items():
                formatted += f"  • {key}: {value}\n"
        
        formatted += "\nKEY DIFFERENCES:\n"
        for diff in comparison_data['key_differences']:
            formatted += f"  • {diff}\n"
        
        formatted += "\nAREAS OF AGREEMENT:\n"
        for agreement in comparison_data['areas_of_agreement']:
            formatted += f"  • {agreement}\n"
        
        return formatted
    
    except Exception as e:
        logfire.error("compare_data error", error=str(e), topic=topic)
        return f"Error comparing data: {str(e)}"

async def main():
    """Main interactive research loop."""
    print("🔬 Research Agent Initialized")
    print("=" * 60)
    print("Commands: Ask research questions or type 'EXIT' to quit\n")
    
    message_history = []
    
    while True:
        user_input = input("\n📝 Your query: ").strip()
        
        if user_input.upper() in ["EXIT", "QUIT"]:
            print("\n👋 Research Agent shutting down. Goodbye!")
            break
        
        if not user_input:
            print("Please enter a research query.")
            continue
        
        print("\n🔍 Processing your research request...")
        
        try:
            response = await agent.run(user_input, message_history=message_history)
            
            # Display structured output
            if hasattr(response, 'data') and response.data:
                print("\n" + "=" * 60)
                print("📊 RESEARCH FINDINGS")
                print("=" * 60)
                
                print(f"\n📋 Summary:\n{response.data.summary}\n")
                
                print(f"🎯 Confidence Level: {response.data.confidence.upper()}\n")
                
                if response.data.key_findings:
                    print("🔑 Key Findings:")
                    for i, finding in enumerate(response.data.key_findings, 1):
                        print(f"   {i}. {finding}")
                
                print(f"\n📚 Sources ({len(response.data.sources)}):")
                for source in response.data.sources:
                    print(f"   • {source}")
                
                print(f"\n💡 Analysis:\n{response.data.analysis}\n")
                print("=" * 60)
            else:
                print(f"\nAgent Response: {response.output}")
            
            message_history = response.all_messages()
        
        except Exception as e:
            logfire.error("main loop error", error=str(e))
            print(f"\n❌ Error processing request: {str(e)}")
            print("Please try again with a different query.\n")

if __name__ == "__main__":
    asyncio.run(main())