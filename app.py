import gradio as gr
from research_assistant import run_research_pipeline
import time

# --- UI Helper Functions ---


def format_plan(plan_list):
    """Formats the research plan list into a rich Markdown string."""
    if not plan_list:
        return "*No questions generated yet...*"

    formatted = "### 📋 Research Questions\n\n"
    for i, q in enumerate(plan_list, 1):
        formatted += f"**{i}.** {q}\n\n"
    return formatted


def format_search_details(details):
    """Format search completion details."""
    if isinstance(details, str):
        return details
    return str(details)


def create_circular_progress(percentage):
    """Create circular progress indicator HTML."""
    radius = 70
    circumference = 2 * 3.14159 * radius
    offset = circumference - (percentage / 100) * circumference

    return f"""
    <div class="circular-progress-container">
        <svg class="circular-progress" width="160" height="160">
            <defs>
                <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#764ba2;stop-opacity:1" />
                </linearGradient>
            </defs>
            <circle class="progress-circle-bg" cx="80" cy="80" r="{radius}"></circle>
            <circle class="progress-circle" cx="80" cy="80" r="{radius}"
                    stroke-dasharray="{circumference}"
                    stroke-dashoffset="{offset}"></circle>
        </svg>
        <div class="progress-text">{int(percentage)}%</div>
        <div class="progress-label">Processing</div>
    </div>
    """


# --- Main Gradio Interface Logic ---

def research_interface(topic):
    """
    Main Gradio interface function with enhanced progress tracking.
    """
    if not topic or not topic.strip():
        gr.Warning("⚠️ Please enter a research topic")
        return {comp: gr.update() for comp in all_outputs}

    # --- Initial State Setup ---

    initial_ui_state = {
        planner_accordion: gr.update(open=True),
        planner_status: gr.update(value="⏳ Initializing research planner..."),
        planner_output: gr.update(value=""),
        search_accordion: gr.update(open=False),
        search_status: gr.update(value=""),
        search_output: gr.update(value=""),
        synthesis_accordion: gr.update(open=False),
        synthesis_status: gr.update(value=""),
        files_accordion: gr.update(open=False),
        files_status: gr.update(value=""),
        md_file_output: gr.update(value=None, visible=False),
        pdf_file_output: gr.update(value=None, visible=False),
        final_report_output: gr.update(value="*🔄 Processing your research request...*"),
        progress_bar: gr.update(value=create_circular_progress(0), visible=True),
        stats_box: gr.update(value="**Status:** Starting research pipeline...", visible=True),
    }
    yield initial_ui_state

    # --- Run Pipeline and Handle Updates ---
    total_questions = 0
    completed_questions = 0

    for update in run_research_pipeline(topic, silent=True):
        status = update.get("status")
        details = update.get("details")

        if status == "planner_start":
            yield {
                planner_status: gr.update(value=f"⏳ {details}"),
                progress_bar: gr.update(value=create_circular_progress(10)),
                stats_box: gr.update(
                    value=f"**Phase:** Planning\n**Status:** {details}")
            }

        elif status == "planner_end":
            total_questions = len(details)
            yield {
                planner_status: gr.update(value="✅ Research plan created successfully"),
                planner_output: gr.update(value=format_plan(details)),
                planner_accordion: gr.update(open=False),
                search_accordion: gr.update(open=True),
                progress_bar: gr.update(value=create_circular_progress(25)),
                stats_box: gr.update(
                    value=f"**Phase:** Planning Complete\n**Questions Generated:** {total_questions}"
                )
            }

        elif status == "search_start":
            yield {
                search_status: gr.update(value=f"🔍 {details}"),
                progress_bar: gr.update(value=create_circular_progress(30)),
                stats_box: gr.update(
                    value=f"**Phase:** Research\n**Questions:** {total_questions}\n**Status:** Starting research"
                )
            }

        elif status == "search_progress":
            completed_questions += 1
            progress_value = 0.3 + \
                (0.4 * completed_questions / max(total_questions, 1))
            yield {
                search_status: gr.update(value=f"🔍 {details}"),
                progress_bar: gr.update(value=create_circular_progress(progress_value * 100)),
                stats_box: gr.update(
                    value=f"**Phase:** Research\n**Progress:** {completed_questions}/{total_questions} ({int(progress_value * 100)}%)\n**Current:** {details[:60]}..."
                )
            }

        elif status == "search_end":
            yield {
                search_status: gr.update(value="✅ Research completed successfully"),
                search_output: gr.update(value=format_search_details(details)),
                search_accordion: gr.update(open=False),
                synthesis_accordion: gr.update(open=True),
                progress_bar: gr.update(value=create_circular_progress(70)),
                stats_box: gr.update(
                    value=f"**Phase:** Research Complete\n**Answers Gathered:** {completed_questions}/{total_questions}"
                )
            }

        elif status == "synthesis_start":
            yield {
                synthesis_status: gr.update(value=f"📝 {details}"),
                progress_bar: gr.update(value=create_circular_progress(75)),
                stats_box: gr.update(
                    value=f"**Phase:** Synthesis\n**Status:** {details}")
            }

        elif status == "synthesis_end":
            yield {
                synthesis_status: gr.update(value=f"✅ {details}"),
                synthesis_accordion: gr.update(open=False),
                files_accordion: gr.update(open=True),
                progress_bar: gr.update(value=create_circular_progress(90)),
                stats_box: gr.update(
                    value=f"**Phase:** Synthesis Complete\n**Status:** {details}")
            }

        elif status == "saving_start":
            yield {
                files_status: gr.update(value=f"💾 {details}"),
                progress_bar: gr.update(value=create_circular_progress(95)),
                stats_box: gr.update(
                    value=f"**Phase:** Saving\n**Status:** {details}")
            }

        elif status == "complete":
            final_report = update.get("report")
            md_file = update.get("md_file")
            pdf_file = update.get("pdf_file")

            yield {
                files_status: gr.update(value="✅ All files saved successfully"),
                md_file_output: gr.update(value=md_file, visible=True),
                pdf_file_output: gr.update(value=pdf_file, visible=True),
                final_report_output: gr.update(value=final_report),
                progress_bar: gr.update(value=create_circular_progress(100)),
                stats_box: gr.update(
                    value=f"**Phase:** Complete ✅ (100%)\n**Questions:** {total_questions}\n**Report Length:** {len(final_report.split())} words",
                    visible=True
                )
            }

        elif status == "error":
            gr.Warning(f"❌ Error: {details}")
            yield {
                stats_box: gr.update(value=f"**Status:** Error ❌\n**Details:** {details}", visible=True),
                final_report_output: gr.update(
                    value=f"## ❌ Error\n\n{details}")
            }
            break


def clear_interface():
    """Reset all interface components."""
    return [
        gr.update(open=True),  # planner_accordion
        gr.update(value=""),  # planner_status
        gr.update(value=""),  # planner_output
        gr.update(open=False),  # search_accordion
        gr.update(value=""),  # search_status
        gr.update(value=""),  # search_output
        gr.update(open=False),  # synthesis_accordion
        gr.update(value=""),  # synthesis_status
        gr.update(open=False),  # files_accordion
        gr.update(value=""),  # files_status
        gr.update(value=None, visible=False),  # md_file_output
        gr.update(value=None, visible=False),  # pdf_file_output
        gr.update(
            value="*Your comprehensive research report will appear here once the analysis is complete.*"),
        gr.update(value="", visible=False),  # progress_bar
        gr.update(value="", visible=False),  # stats_box
    ]


# --- Gradio UI Layout ---

custom_css = """
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    :root {
        --primary-color: #667eea;
        --primary-dark: #5568d3;
        --secondary-color: #764ba2;
        --accent-color: #48bb78;
        --accent-hover: #38a169;
        --error-color: #f56565;
        --warning-color: #ed8936;
        --info-color: #4299e1;
        --bg-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --bg-gradient-light: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
        --shadow-sm: 0 2px 8px rgba(0,0,0,0.08);
        --shadow-md: 0 4px 16px rgba(0,0,0,0.12);
        --shadow-lg: 0 10px 40px rgba(102, 126, 234, 0.25);
        --shadow-xl: 0 20px 60px rgba(0,0,0,0.15);
        --border-radius: 16px;
        --border-radius-sm: 12px;
        --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .dark {
        --bg-primary: #0f172a;
        --bg-secondary: #1e293b;
        --bg-tertiary: #334155;
        --text-primary: #f1f5f9;
        --text-secondary: #cbd5e1;
        --border-color: #475569;
    }
    
    * {
        transition: background-color 0.2s ease, border-color 0.2s ease;
    }
    
    .gradio-container {
        max-width: 100%;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* ========== HEADER ========== */
    #header {
        text-align: center;
        background: var(--bg-gradient);
        padding: 60px 30px;
        border-radius: var(--border-radius);
        margin-bottom: 40px;
        color: white;
        box-shadow: var(--shadow-lg);
        animation: fadeInDown 0.8s cubic-bezier(0.16, 1, 0.3, 1);
        position: relative;
        overflow: hidden;
    }
    
    #header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: radial-gradient(circle at 30% 50%, rgba(255,255,255,0.1) 0%, transparent 60%);
        pointer-events: none;
    }
    
    #header h1 {
        font-size: 3.5em;
        margin-bottom: 16px;
        font-weight: 800;
        text-shadow: 2px 4px 8px rgba(0,0,0,0.2);
        letter-spacing: -0.02em;
        position: relative;
        z-index: 1;
    }
    
    #header p {
        font-size: 1.4em;
        opacity: 0.95;
        font-weight: 300;
        letter-spacing: 0.01em;
        position: relative;
        z-index: 1;
    }
    
    /* ========== INPUT SECTION ========== */
    .input-container {
        background: white;
        padding: 32px;
        border-radius: var(--border-radius);
        box-shadow: var(--shadow-md);
        margin-bottom: 24px;
        animation: fadeInUp 0.6s ease-out 0.2s backwards;
    }
    
    .dark .input-container {
        background: var(--bg-secondary);
    }
    
    #topic_input {
        margin-bottom: 0 !important;
    }
    
    #topic_input textarea {
        font-size: 17px !important;
        border: 2px solid #e5e7eb !important;
        border-radius: var(--border-radius-sm) !important;
        padding: 16px !important;
        transition: var(--transition) !important;
        font-weight: 400;
        line-height: 1.6;
    }
    
    #topic_input textarea:focus {
        border-color: var(--primary-color) !important;
        box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.12) !important;
        transform: translateY(-1px);
        outline: none !important;
    }
    
    .dark #topic_input textarea {
        background-color: var(--bg-tertiary);
        border-color: var(--border-color) !important;
        color: var(--text-primary);
    }
    
    #topic_input label {
        font-weight: 600 !important;
        font-size: 1.1em !important;
        margin-bottom: 12px !important;
        color: #1f2937;
    }
    
    .dark #topic_input label {
        color: var(--text-primary);
    }
    
    /* ========== BUTTONS ========== */
    .button-container {
        display: flex;
        gap: 12px;
        flex-direction: column;
    }
    
    button.primary {
        background: var(--bg-gradient) !important;
        border: none !important;
        border-radius: var(--border-radius-sm) !important;
        font-weight: 600 !important;
        font-size: 1.15em !important;
        padding: 18px 32px !important;
        transition: var(--transition) !important;
        box-shadow: var(--shadow-md) !important;
        color: white !important;
        cursor: pointer;
        position: relative;
        overflow: hidden;
    }
    
    button.primary::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255,255,255,0.2);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }
    
    button.primary:hover::before {
        width: 300px;
        height: 300px;
    }
    
    button.primary:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.35) !important;
    }
    
    button.primary:active {
        transform: translateY(-1px);
    }
    
    button.secondary {
        background: white !important;
        border: 2px solid #e5e7eb !important;
        border-radius: var(--border-radius-sm) !important;
        font-weight: 600 !important;
        color: #4b5563 !important;
        transition: var(--transition) !important;
    }
    
    button.secondary:hover {
        border-color: var(--primary-color) !important;
        background: #f9fafb !important;
        transform: translateY(-1px);
    }
    
    .dark button.secondary {
        background: var(--bg-tertiary) !important;
        border-color: var(--border-color) !important;
        color: var(--text-primary) !important;
    }
    
    /* ========== STATS BOX ========== */
    #stats_box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
        border-left: 5px solid var(--primary-color);
        padding: 24px 28px;
        border-radius: var(--border-radius-sm);
        margin: 24px 0;
        font-size: 1em;
        animation: slideInLeft 0.5s ease-out;
        box-shadow: var(--shadow-sm);
        backdrop-filter: blur(10px);
    }
    
    .dark #stats_box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
    }
    
    #stats_box strong {
        color: var(--primary-color);
        font-weight: 700;
    }
    
    /* ========== PROGRESS SECTION ========== */
    .progress-section {
        background: white;
        padding: 32px;
        border-radius: var(--border-radius);
        margin-top: 24px;
        box-shadow: var(--shadow-md);
        animation: fadeInUp 0.6s ease-out 0.4s backwards;
    }
    
    .dark .progress-section {
        background: var(--bg-secondary);
    }
    
    .progress-section > .markdown h2 {
        font-size: 1.8em;
        font-weight: 700;
        margin-bottom: 24px;
        color: #1f2937;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .dark .progress-section > .markdown h2 {
        color: var(--text-primary);
    }
    
    /* ========== CLEAR BUTTON ========== */
    #clear_button_container {
        display: flex;
        justify-content: flex-end;
        margin-top: 8px;
    }
    
    #clear_button {
        background: transparent !important;
        border: none !important;
        color: #9ca3af !important;
        font-size: 0.9em !important;
        font-weight: 500 !important;
        padding: 4px 8px !important;
        box-shadow: none !important;
        min-width: auto !important;
    }
    
    #clear_button:hover {
        color: var(--error-color) !important;
        background: #fef2f2 !important;
        border-radius: var(--border-radius-sm) !important;
    }
    
    .dark #clear_button {
        color: var(--text-secondary) !important;
    }
    
    .dark #clear_button:hover {
        background: rgba(239, 68, 68, 0.1) !important;
        color: var(--error-color) !important;
    }
    
    /* ========== CIRCULAR PROGRESS BAR ========== */
    #progress_bar {
        margin: 24px 0;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    
    .circular-progress-container {
        position: relative;
        width: 160px;
        height: 160px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .circular-progress {
        transform: rotate(-90deg);
    }
    
    .progress-circle-bg {
        fill: none;
        stroke: #e5e7eb;
        stroke-width: 12;
    }
    
    .dark .progress-circle-bg {
        stroke: var(--bg-tertiary);
    }
    
    .progress-circle {
        fill: none;
        stroke: url(#gradient);
        stroke-width: 12;
        stroke-linecap: round;
        transition: stroke-dashoffset 0.4s ease-out;
    }
    
    .progress-text {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        font-size: 2em;
        font-weight: 700;
        color: var(--primary-color);
    }
    
    .progress-label {
        position: absolute;
        bottom: 35px;
        left: 50%;
        transform: translateX(-50%);
        font-size: 0.9em;
        color: #6b7280;
        font-weight: 500;
    }
    
    .dark .progress-label {
        color: var(--text-secondary);
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    /* ========== ACCORDION ========== */
    .accordion {
        border: 2px solid #e5e7eb !important;
        border-radius: var(--border-radius-sm) !important;
        margin-bottom: 20px !important;
        transition: var(--transition) !important;
        overflow: hidden;
        background: white;
    }
    
    .accordion:hover {
        border-color: var(--primary-color) !important;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.15) !important;
        transform: translateY(-2px);
    }
    
    .dark .accordion {
        border-color: var(--border-color) !important;
        background: var(--bg-primary);
    }
    
    .accordion .label-wrap {
        padding: 20px 24px !important;
        font-weight: 600 !important;
        font-size: 1.1em !important;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.03) 0%, rgba(118, 75, 162, 0.03) 100%);
    }
    
    .dark .accordion .label-wrap {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
    }
    
    /* ========== PDF VIEWER ========== */
    #pdf_viewer {
        margin-top: 24px;
    }
    
    #pdf_viewer iframe {
        box-shadow: var(--shadow-lg);
        border-radius: var(--border-radius-sm);
    }
    
    .dark #pdf_viewer iframe {
        border-color: var(--border-color);
    }
    
    /* ========== FILE DOWNLOAD SECTION ========== */
    .file-download-section {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        padding: 28px;
        border-radius: var(--border-radius-sm);
        margin-top: 16px;
        box-shadow: var(--shadow-sm);
        border: 2px solid #a7f3d0;
    }
    
    .dark .file-download-section {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.15) 100%);
        border-color: rgba(16, 185, 129, 0.3);
    }
    
    /* ========== REPORT CONTAINER ========== */
    .report-container {
        background: white;
        padding: 48px;
        border-radius: var(--border-radius);
        box-shadow: var(--shadow-lg);
        margin-top: 32px;
        animation: fadeInUp 0.8s ease-out 0.6s backwards;
        border: 1px solid #e5e7eb;
    }
    
    .dark .report-container {
        background: var(--bg-secondary);
        border-color: var(--border-color);
    }
    
    .report-container > .markdown:first-child h2 {
        font-size: 2em;
        font-weight: 700;
        margin-bottom: 32px;
        color: #1f2937;
        border-bottom: 3px solid var(--primary-color);
        padding-bottom: 16px;
    }
    
    .dark .report-container > .markdown:first-child h2 {
        color: var(--text-primary);
    }
    
    #final_report_output {
        line-height: 1.8;
        font-size: 1.05em;
        color: #374151;
    }
    
    .dark #final_report_output {
        color: var(--text-secondary);
    }
    
    #final_report_output h1 {
        color: var(--primary-color);
        border-bottom: 3px solid var(--primary-color);
        padding-bottom: 12px;
        margin-top: 40px;
        margin-bottom: 24px;
        font-weight: 700;
        font-size: 2.2em;
    }
    
    #final_report_output h2 {
        color: var(--secondary-color);
        margin-top: 32px;
        margin-bottom: 20px;
        border-bottom: 2px solid #e5e7eb;
        padding-bottom: 10px;
        font-weight: 600;
        font-size: 1.8em;
    }
    
    #final_report_output h3 {
        color: #1f2937;
        margin-top: 24px;
        margin-bottom: 16px;
        font-weight: 600;
        font-size: 1.4em;
    }
    
    .dark #final_report_output h3 {
        color: var(--text-primary);
    }
    
    #final_report_output p {
        margin-bottom: 16px;
    }
    
    #final_report_output ul, #final_report_output ol {
        margin-left: 24px;
        margin-bottom: 16px;
    }
    
    #final_report_output li {
        margin-bottom: 8px;
    }
    
    #final_report_output code {
        background: #f3f4f6;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 0.9em;
        color: #be185d;
    }
    
    .dark #final_report_output code {
        background: var(--bg-tertiary);
        color: #f9a8d4;
    }
    
    /* ========== ANIMATIONS ========== */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    /* ========== FOOTER ========== */
    .footer {
        margin-top: 60px;
        padding: 40px 20px;
        text-align: center;
        border-top: 2px solid #e5e7eb;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.03) 0%, rgba(118, 75, 162, 0.03) 100%);
        border-radius: var(--border-radius);
    }
    
    .dark .footer {
        border-top-color: var(--border-color);
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
    }
    
    .footer p {
        margin: 8px 0;
        color: #6b7280;
    }
    
    .dark .footer p {
        color: var(--text-secondary);
    }
    
    .footer strong {
        color: var(--primary-color);
        font-size: 1.2em;
    }
    
    /* ========== SCROLLBAR ========== */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f3f4f6;
        border-radius: 10px;
    }
    
    .dark ::-webkit-scrollbar-track {
        background: var(--bg-tertiary);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary-color);
        border-radius: 10px;
        border: 2px solid #f3f4f6;
    }
    
    .dark ::-webkit-scrollbar-thumb {
        border-color: var(--bg-tertiary);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--primary-dark);
    }
    
    /* ========== RESPONSIVE ========== */
    @media (max-width: 768px) {
        .gradio-container {
            padding: 16px;
        }
        
        #header h1 {
            font-size: 2.2em;
        }
        
        #header p {
            font-size: 1.1em;
        }
        
        .input-container {
            padding: 24px;
        }
        
        .progress-section {
            padding: 24px;
        }
        
        .report-container {
            padding: 32px 24px;
        }
        
        button.primary {
            padding: 16px 24px !important;
            font-size: 1.05em !important;
        }
    }
    
    /* ========== LOADING STATES ========== */
    .processing {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    /* ========== TOOLTIPS & BADGES ========== */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85em;
        font-weight: 600;
        margin: 0 4px;
    }
    
    .badge-success {
        background: #d1fae5;
        color: #065f46;
    }
    
    .badge-info {
        background: #dbeafe;
        color: #1e40af;
    }
    
    .badge-warning {
        background: #fed7aa;
        color: #92400e;
    }
"""

# Create the Gradio interface
with gr.Blocks(
    theme=gr.themes.Soft(
        primary_hue="indigo",
        secondary_hue="purple",
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Inter")
    ).set(
        body_background_fill="*neutral_50",
        body_background_fill_dark="*neutral_900",
    ),
    css=custom_css,
    title="AI Research Assistant",
    analytics_enabled=False
) as demo:

    # Header
    with gr.Row(elem_id="header"):
        gr.HTML("""
            <div>
                <h1>🤖 AI Research Assistant</h1>
                <p>Automated multi-agent research system powered by advanced AI</p>
            </div>
        """)

    # Input Section
    with gr.Row(elem_classes="input-row"):
        with gr.Column():
            topic_input = gr.Textbox(
                label="🎯 Research Topic",
                placeholder="Enter any topic (e.g., 'The impact of quantum computing on cryptography', 'Future of renewable energy')",
                lines=2,
                elem_id="topic_input"
            )
            with gr.Row(elem_id="clear_button_container"):
                clear_button = gr.Button(
                    "Clear",
                    elem_id="clear_button"
                )
    with gr.Row(elem_classes="start-button-row"):
        start_button = gr.Button(
            "Start Research",
            variant="primary",
            size="lg",
            elem_classes="primary"
        )

    # Progress Section
    with gr.Column(elem_classes="progress-section"):
        gr.Markdown("## 📊 Research Pipeline Progress")

        # Stats box
        stats_box = gr.Markdown(
            value="",
            visible=False,
            elem_id="stats_box"
        )

        # Circular Progress Indicator
        progress_bar = gr.HTML(
            value="",
            visible=False,
            elem_id="progress_bar"
        )

        with gr.Accordion("🎯 Step 1: Research Planning", open=True, elem_classes="accordion") as planner_accordion:
            planner_status = gr.Textbox(
                label="Status",
                interactive=False,
                show_label=False,
                container=False
            )
            planner_output = gr.Markdown(label="Plan Details")

        with gr.Accordion("🔍 Step 2: Information Gathering", open=False, elem_classes="accordion") as search_accordion:
            search_status = gr.Textbox(
                label="Status",
                interactive=False,
                show_label=False,
                container=False
            )
            search_output = gr.Textbox(
                label="Research Summary",
                interactive=False,
                lines=3
            )

        with gr.Accordion("📝 Step 3: Report Synthesis", open=False, elem_classes="accordion") as synthesis_accordion:
            synthesis_status = gr.Textbox(
                label="Status",
                interactive=False,
                show_label=False,
                container=False
            )

        with gr.Accordion("💾 Step 4: File Generation", open=False, elem_classes="accordion") as files_accordion:
            files_status = gr.Textbox(
                label="Status",
                interactive=False,
                show_label=False,
                container=False
            )
            with gr.Row(elem_classes="file-download-section"):
                with gr.Column(scale=1):
                    md_file_output = gr.File(
                        label="📄 Markdown Report",
                        visible=False,
                        interactive=False
                    )
                with gr.Column(scale=1):
                    pdf_file_output = gr.File(
                        label="📕 PDF Report (Download)",
                        visible=False,
                        interactive=False
                    )

    # Final Report
    with gr.Column(elem_classes="report-container"):
        gr.Markdown("## 📑 Final Research Report")
        final_report_output = gr.Markdown(
            elem_id="final_report_output",
            value="*Your comprehensive research report will appear here once the analysis is complete.*"
        )

    # Footer
    gr.HTML("""
        <div class="footer">
            <p><strong>🤖 AI Research Assistant</strong></p>
            <p>Powered by multi-agent AI system • Real-time research synthesis • Professional reports</p>
            <p style="font-size: 0.85em; margin-top: 10px;">
                Built with Gradio & Google Gemini API
            </p>
        </div>
    """)

    # Define all outputs for easier management
    all_outputs = [
        planner_accordion, planner_status, planner_output,
        search_accordion, search_status, search_output,
        synthesis_accordion, synthesis_status,
        files_accordion, files_status,
        md_file_output, pdf_file_output,
        final_report_output,
        progress_bar,
        stats_box
    ]

    # Connect button to the main function
    start_event = start_button.click(
        fn=research_interface,
        inputs=topic_input,
        outputs=all_outputs
    )

    # Clear button functionality
    clear_button.click(
        fn=clear_interface,
        inputs=None,
        outputs=all_outputs,
        cancels=[start_event]
    )

    # Allow Enter key to start research
    submit_event = topic_input.submit(
        fn=research_interface,
        inputs=topic_input,
        outputs=all_outputs
    )
    clear_button.click(None, None, None, cancels=[submit_event])


if __name__ == "__main__":
    demo.launch()
