# import os
# import google.generativeai as genai
# from dotenv import load_dotenv

# load_dotenv()


# def configure():
#     genai.configure(api_key=os.environ["GEMINI_API_KEY"])
#     return genai.GenerativeModel('gemini-2.5-flash')


# def planner_agent(model, topic: str, silent=False) -> list[str]:
#     if not silent:
#         print("Planner Agent: Creating a research plan...")
#     prompt = f"""
#     You are an expert research planner. Your task is to break down the following topic
#     into 3-5 specific, answerable questions. Return these questions as a Python list of strings.

#     TOPIC: "{topic}"

#     Example output: ["question 1", "question 2", "question 3"]
#     """
#     try:
#         response = model.generate_content(prompt)
#         plan_str = response.text.strip().replace(
#             '[', '').replace(']', '').replace('"', '')
#         plan = [q.strip() for q in plan_str.split(',') if q.strip()]

#         if not silent:
#             print("Plan created:")
#             for i, q in enumerate(plan, 1):
#                 print(f"   {i}. {q}")
#         return plan
#     except Exception as e:
#         print(f"Error in Planner Agent: {e}")
#         return []


# def search_agent(model, question: str, silent=False) -> str:
#     if not silent:
#         print(f"Search Agent: Researching question: '{question}'...")
#     try:
#         prompt = f"Provide a detailed answer to the following question: {question}"
#         response = model.generate_content(prompt)

#         if not silent:
#             print("   - Information found.")
#         return response.text
#     except Exception as e:
#         print(f"Error in Search Agent: {e}")
#         return ""


# def synthesizer_agent(model, topic: str, research_results: list, silent=False) -> str:
#     if not silent:
#         print("Synthesizer Agent: Writing the final report...")

#     research_notes = ""
#     for question, data in research_results:
#         research_notes += f"### Question: {question}\n### Research Data:\n{data}\n\n---\n\n"

#     prompt = f"""
#     You are an expert research analyst. Your task is to synthesize the provided research notes
#     into a comprehensive, well-structured report on the topic: "{topic}".

#     The report should have an introduction, a body that covers the key findings from the notes,
#     and a conclusion. Use the information from the research notes ONLY.

#     ## Research Notes ##
#     {research_notes}
#     """
#     try:
#         response = model.generate_content(prompt)
#         return response.text
#     except Exception as e:
#         print(f"Error in Synthesizer Agent: {e}")
#         return "Error: Could not generate the final report."


# def save_markdown(topic: str, report: str, output_dir: str) -> str:
#     """Save the research report as a Markdown file inside a specific directory."""
#     os.makedirs(output_dir, exist_ok=True)
#     filename = os.path.join(output_dir, f"{topic.replace(' ', '_')}_report.md")
#     with open(filename, 'w', encoding='utf-8') as f:
#         f.write(f"# Research Report: {topic}\n\n")
#         f.write(report)
#     return filename


# def save_pdf(topic: str, report: str, output_dir: str) -> str:
#     """Convert the Markdown report to PDF using xhtml2pdf and save it in a specific directory."""
#     try:
#         import markdown2
#         from xhtml2pdf import pisa

#         os.makedirs(output_dir, exist_ok=True)
#         pdf_filename = os.path.join(
#             output_dir, f"{topic.replace(' ', '_')}_report.pdf")

#         # Convert markdown to HTML
#         html_content = f"""
#         <!DOCTYPE html>
#         <html>
#         <head>
#             <meta charset="utf-8">
#             <style>
#                 @page {{ size: letter; margin: 2cm; }}
#                 body {{ font-family: Arial, Helvetica, sans-serif; line-height: 1.6; color: #333; }}
#                 h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; margin-top: 0; }}
#                 h2 {{ color: #34495e; margin-top: 20px; border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
#                 h3 {{ color: #7f8c8d; margin-top: 15px; }}
#                 p {{ margin-bottom: 10px; }}
#                 code {{ background-color: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: 'Courier New', monospace; }}
#                 pre {{ background-color: #f4f4f4; padding: 10px; border-radius: 5px; overflow-x: auto; font-family: 'Courier New', monospace; }}
#                 ul, ol {{ margin-left: 20px; }}
#             </style>
#         </head>
#         <body>
#             <h1>Research Report: {topic}</h1>
#             {markdown2.markdown(report)}
#         </body>
#         </html>
#         """

#         # Create PDF from HTML
#         with open(pdf_filename, 'wb') as pdf_file:
#             pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)

#         if pisa_status.err:
#             print(f"Warning: PDF created but with some errors.")

#         return pdf_filename
#     except ImportError as e:
#         print(f"\nWarning: Could not create PDF. Missing required packages.")
#         print(f"Install with: pip install markdown2 xhtml2pdf")
#         print(f"Error: {e}")
#         return None
#     except Exception as e:
#         print(f"Error creating PDF: {e}")
#         return None


# def run_research_pipeline(topic: str, silent=False):
#     """
#     Runs the full research pipeline, yielding detailed progress updates.
#     """
#     # --- Setup ---
#     if not topic.strip():
#         yield {"status": "error", "details": "A topic is required to begin research."}
#         return

#     sanitized_topic = "".join(
#         c for c in topic if c.isalnum() or c in " _-").rstrip()
#     output_dir = sanitized_topic.replace(
#         " ", "_") if sanitized_topic else "research_output"

#     yield {"status": "starting", "details": f"Output will be saved to '{output_dir}' folder."}

#     try:
#         model = configure()
#     except Exception as e:
#         yield {"status": "error", "details": f"Error configuring model: {e}"}
#         return

#     # --- Step 1: Planner ---
#     yield {"status": "planner_start", "details": "Breaking down the topic into research questions..."}
#     research_plan = planner_agent(model, topic, silent=silent)
#     if not research_plan:
#         yield {"status": "error", "details": "Could not create a research plan."}
#         return
#     yield {"status": "planner_end", "details": research_plan}

#     # --- Step 2: Search ---
#     yield {"status": "search_start", "details": "Starting research for each question..."}
#     research_results = []
#     for i, question in enumerate(research_plan):
#         yield {"status": "search_progress", "details": f"({i+1}/{len(research_plan)}) Researching: {question}"}
#         research_data = search_agent(model, question, silent=silent)
#         if research_data:
#             research_results.append((question, research_data))
#     yield {"status": "search_end", "details": f"Found information for {len(research_results)} questions."}

#     if not research_results:
#         yield {"status": "error", "details": "Could not find any information during research."}
#         return

#     # --- Step 3: Synthesizer ---
#     yield {"status": "synthesis_start", "details": "Synthesizing the final report..."}
#     final_report = synthesizer_agent(
#         model, topic, research_results, silent=silent)
#     yield {"status": "synthesis_end", "details": "Report synthesis complete."}

#     # --- Step 4: Save Outputs ---
#     yield {"status": "saving_start", "details": "Saving report files..."}
#     md_file = save_markdown(topic, final_report, output_dir)
#     pdf_file = save_pdf(topic, final_report, output_dir)
#     yield {"status": "saving_end", "details": f"Files saved:\n- {md_file}\n- {pdf_file}"}

#     # Yield a final 'complete' status with all the necessary data for the UI
#     yield {
#         "status": "complete",
#         "details": "Research complete!",
#         "report": final_report,
#         "md_file": md_file,
#         "pdf_file": pdf_file,
#     }


# def main_cli():
#     """Original command-line interface function."""
#     topic = input("What topic would you like me to research today? ")

#     # Use a simple loop to consume the generator's progress updates
#     report, md_path, pdf_path = None, None, None
#     for update in run_research_pipeline(topic):
#         print(update.get("details"))
#         if update.get("status") == "complete":
#             report = update.get("report")
#             md_path = update.get("md_file")
#             pdf_path = update.get("pdf_file")

#     if report:
#         print("\n\n--- FINAL RESEARCH REPORT ---")
#         print(report)
#         print("--- END OF REPORT ---")
#         if md_path:
#             print(f"✓ Markdown saved: {md_path}")
#         if pdf_path:
#             print(f"✓ PDF saved: {pdf_path}")


# if __name__ == "__main__":
#     main_cli()

import os
import re
from typing import List, Tuple, Optional, Generator, Dict, Any
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---


class Config:
    """Centralized configuration management."""
    GEMINI_MODEL = 'gemini-2.5-flash'
    MAX_QUESTIONS = 5
    MIN_QUESTIONS = 3
    DEFAULT_OUTPUT_DIR = "research_output"

    @staticmethod
    def get_api_key() -> str:
        """Get API key from environment with validation."""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in environment variables")
        return api_key


# --- Utility Functions ---

def sanitize_filename(text: str, max_length: int = 100) -> str:
    """Sanitize text for use in filenames."""
    # Remove invalid characters
    sanitized = re.sub(r'[^\w\s-]', '', text)
    # Replace spaces with underscores
    sanitized = re.sub(r'\s+', '_', sanitized)
    # Truncate to max length
    return sanitized[:max_length].strip('_')


def ensure_directory(directory: str) -> Path:
    """Ensure directory exists and return Path object."""
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


# --- Agent Classes ---

class GeminiAgent:
    """Base class for all AI agents."""

    def __init__(self, model: genai.GenerativeModel, silent: bool = False):
        self.model = model
        self.silent = silent

    def log(self, message: str):
        """Log message if not in silent mode."""
        if not self.silent:
            print(message)

    def generate_with_retry(self, prompt: str, max_retries: int = 3) -> Optional[str]:
        """Generate content with retry logic."""
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                self.log(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise
        return None


class PlannerAgent(GeminiAgent):
    """Agent responsible for creating research plans."""

    def create_plan(self, topic: str) -> List[str]:
        """Break down topic into specific research questions."""
        self.log("🎯 Planner Agent: Creating research plan...")

        prompt = f"""You are an expert research planner. Break down the following topic into {Config.MIN_QUESTIONS}-{Config.MAX_QUESTIONS} specific, answerable research questions.

TOPIC: "{topic}"

INSTRUCTIONS:
- Each question should be clear, focused, and answerable
- Cover different aspects of the topic
- Return ONLY a Python list of strings, no other text
- Format: ["question 1", "question 2", "question 3"]

OUTPUT (list only):"""

        try:
            response = self.generate_with_retry(prompt)
            if not response:
                return []

            # Parse the response more robustly
            questions = self._parse_questions(response)

            if questions:
                self.log(f"✅ Created {len(questions)} research questions:")
                for i, q in enumerate(questions, 1):
                    self.log(f"   {i}. {q}")

            return questions

        except Exception as e:
            self.log(f"❌ Error in Planner Agent: {e}")
            return []

    def _parse_questions(self, response: str) -> List[str]:
        """Parse questions from various response formats."""
        # Try to extract list-like structure
        match = re.search(r'\[([^\]]+)\]', response)
        if match:
            content = match.group(1)
            # Split by comma and clean
            questions = [
                q.strip().strip('"').strip("'")
                for q in content.split(',')
            ]
            return [q for q in questions if q and len(q) > 10]

        # Fallback: split by newlines
        lines = [line.strip() for line in response.split('\n')]
        questions = []
        for line in lines:
            # Remove numbering and clean
            cleaned = re.sub(r'^\d+[\.)]\s*', '', line).strip('"').strip("'")
            if cleaned and len(cleaned) > 10:
                questions.append(cleaned)

        return questions[:Config.MAX_QUESTIONS]


class SearchAgent(GeminiAgent):
    """Agent responsible for gathering information."""

    def research_question(self, question: str) -> str:
        """Research a specific question and return detailed answer."""
        self.log(f"🔍 Researching: {question[:60]}...")

        prompt = f"""You are an expert researcher. Provide a comprehensive, well-structured answer to the following question.

QUESTION: {question}

INSTRUCTIONS:
- Provide detailed, factual information
- Include specific examples and data where relevant
- Structure your answer with clear sections
- Be comprehensive but concise (300-500 words)
- Use markdown formatting for better readability

ANSWER:"""

        try:
            response = self.generate_with_retry(prompt)
            if response:
                self.log("   ✓ Information gathered")
            return response or ""

        except Exception as e:
            self.log(f"   ❌ Error researching question: {e}")
            return ""


class SynthesizerAgent(GeminiAgent):
    """Agent responsible for synthesizing final reports."""

    def synthesize_report(self, topic: str, research_results: List[Tuple[str, str]]) -> str:
        """Synthesize research results into a comprehensive report."""
        self.log("📝 Synthesizer Agent: Creating final report...")

        # Build research notes
        research_notes = self._build_research_notes(research_results)

        prompt = f"""You are an expert research analyst. Synthesize the provided research notes into a comprehensive, professional report on: "{topic}"

## Research Notes
{research_notes}

## Instructions
Create a well-structured report with:
1. **Executive Summary** (2-3 paragraphs overview)
2. **Introduction** (context and scope)
3. **Main Body** (organized by key themes/findings from the research)
4. **Key Insights** (bullet points of main takeaways)
5. **Conclusion** (summary and implications)

Use markdown formatting with proper headers, bullet points, and emphasis where appropriate.
Base your report ONLY on the provided research notes.

## REPORT:"""

        try:
            response = self.generate_with_retry(prompt)
            if response:
                self.log("✅ Report synthesis complete")
            return response or "Error: Could not generate report."

        except Exception as e:
            self.log(f"❌ Error in Synthesizer Agent: {e}")
            return "Error: Could not generate the final report."

    def _build_research_notes(self, research_results: List[Tuple[str, str]]) -> str:
        """Format research results into structured notes."""
        notes = []
        for i, (question, data) in enumerate(research_results, 1):
            notes.append(
                f"### Research Question {i}\n**Q:** {question}\n\n**Findings:**\n{data}\n")
        return "\n---\n\n".join(notes)


# --- File Management ---

class ReportManager:
    """Handles saving and managing report files."""

    def __init__(self, output_dir: str):
        self.output_dir = ensure_directory(output_dir)

    def save_markdown(self, topic: str, report: str) -> str:
        """Save report as Markdown file."""
        filename = self.output_dir / f"{sanitize_filename(topic)}_report.md"

        content = f"# Research Report: {topic}\n\n"
        content += f"*Generated by AI Research Assistant*\n\n"
        content += "---\n\n"
        content += report

        filename.write_text(content, encoding='utf-8')
        return str(filename)

    def save_pdf(self, topic: str, report: str) -> Optional[str]:
        """Save report as PDF file."""
        try:
            import markdown2
            from xhtml2pdf import pisa

            filename = self.output_dir / \
                f"{sanitize_filename(topic)}_report.pdf"

            html_content = self._generate_html(topic, report)

            with open(filename, 'wb') as pdf_file:
                pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)

                if pisa_status.err:
                    print(f"⚠️  PDF created with some warnings")

            return str(filename)

        except ImportError:
            print("\n⚠️  PDF generation unavailable. Install with:")
            print("   pip install markdown2 xhtml2pdf")
            return None
        except Exception as e:
            print(f"❌ Error creating PDF: {e}")
            return None

    def _generate_html(self, topic: str, report: str) -> str:
        """Generate HTML from markdown report."""
        import markdown2

        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Research Report: {topic}</title>
    <style>
        @page {{ size: letter; margin: 2.5cm; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-top: 0;
            font-size: 2.2em;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 8px;
        }}
        h3 {{
            color: #7f8c8d;
            margin-top: 20px;
        }}
        p {{
            margin-bottom: 12px;
            text-align: justify;
        }}
        ul, ol {{
            margin-left: 25px;
            margin-bottom: 15px;
        }}
        li {{
            margin-bottom: 8px;
        }}
        strong {{
            color: #2c3e50;
        }}
        em {{
            color: #7f8c8d;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            color: #e74c3c;
        }}
        pre {{
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            border-left: 4px solid #3498db;
        }}
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 20px;
            margin-left: 0;
            color: #7f8c8d;
            font-style: italic;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
        }}
        .footer {{
            margin-top: 50px;
            padding-top: 20px;
            border-top: 2px solid #ecf0f1;
            text-align: center;
            color: #95a5a6;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Research Report: {topic}</h1>
        <p><em>Generated by AI Research Assistant</em></p>
    </div>
    {markdown2.markdown(report, extras=['tables', 'fenced-code-blocks', 'break-on-newline'])}
    <div class="footer">
        <p>This report was automatically generated using AI-powered research agents.</p>
    </div>
</body>
</html>"""


# --- Main Pipeline ---

def run_research_pipeline(topic: str, silent: bool = False) -> Generator[Dict[str, Any], None, None]:
    """
    Execute the complete research pipeline with progress updates.

    Yields status updates for UI integration.
    """
    # Validation
    if not topic or not topic.strip():
        yield {"status": "error", "details": "A topic is required to begin research."}
        return

    topic = topic.strip()
    output_dir = sanitize_filename(topic) or Config.DEFAULT_OUTPUT_DIR

    yield {
        "status": "starting",
        "details": f"Initializing research pipeline for: {topic}"
    }

    try:
        # Initialize model
        genai.configure(api_key=Config.get_api_key())
        model = genai.GenerativeModel(Config.GEMINI_MODEL)

        # Initialize agents
        planner = PlannerAgent(model, silent)
        searcher = SearchAgent(model, silent)
        synthesizer = SynthesizerAgent(model, silent)
        report_manager = ReportManager(output_dir)

    except Exception as e:
        yield {"status": "error", "details": f"Initialization failed: {str(e)}"}
        return

    # Step 1: Planning
    yield {"status": "planner_start", "details": "Analyzing topic and creating research plan..."}

    research_plan = planner.create_plan(topic)
    if not research_plan:
        yield {"status": "error", "details": "Failed to create research plan. Please try again."}
        return

    yield {"status": "planner_end", "details": research_plan}

    # Step 2: Research
    yield {"status": "search_start", "details": f"Beginning research on {len(research_plan)} questions..."}

    research_results = []
    for i, question in enumerate(research_plan):
        yield {
            "status": "search_progress",
            "details": f"Question {i+1}/{len(research_plan)}: {question[:80]}..."
        }

        answer = searcher.research_question(question)
        if answer:
            research_results.append((question, answer))

    if not research_results:
        yield {"status": "error", "details": "No research data could be gathered. Please try again."}
        return

    yield {
        "status": "search_end",
        "details": f"Research complete: {len(research_results)}/{len(research_plan)} questions answered"
    }

    # Step 3: Synthesis
    yield {"status": "synthesis_start", "details": "Synthesizing findings into comprehensive report..."}

    final_report = synthesizer.synthesize_report(topic, research_results)

    yield {"status": "synthesis_end", "details": "Report synthesis complete"}

    # Step 4: Save files
    yield {"status": "saving_start", "details": "Saving report files..."}

    md_file = report_manager.save_markdown(topic, final_report)
    pdf_file = report_manager.save_pdf(topic, final_report)

    yield {"status": "saving_end", "details": f"Files saved to: {output_dir}/"}

    # Final completion
    yield {
        "status": "complete",
        "details": "Research pipeline completed successfully",
        "report": final_report,
        "md_file": md_file,
        "pdf_file": pdf_file,
    }


# --- CLI Interface ---

def main_cli():
    """Command-line interface for the research assistant."""
    print("=" * 60)
    print("🤖 AI Research Assistant - CLI Mode")
    print("=" * 60)
    print()

    topic = input("📝 Enter research topic: ").strip()

    if not topic:
        print("❌ No topic provided. Exiting.")
        return

    print(f"\n🚀 Starting research on: {topic}\n")

    report_data = {}
    for update in run_research_pipeline(topic, silent=False):
        status = update.get("status")

        if status == "complete":
            report_data = update
        elif status == "error":
            print(f"\n❌ {update.get('details')}")
            return

    if report_data.get("report"):
        print("\n" + "=" * 60)
        print("📑 FINAL RESEARCH REPORT")
        print("=" * 60)
        print()
        print(report_data["report"])
        print()
        print("=" * 60)

        if report_data.get("md_file"):
            print(f"✅ Markdown: {report_data['md_file']}")
        if report_data.get("pdf_file"):
            print(f"✅ PDF: {report_data['pdf_file']}")


if __name__ == "__main__":
    main_cli()
