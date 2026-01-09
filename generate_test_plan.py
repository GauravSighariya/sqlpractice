import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def create_manual_test_plan():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Manual Testing Plan"

    # Define headers
    headers = [
        "Test Case ID", "Category", "Module/Feature", "Test Description", 
        "Pre-conditions", "Test Steps", "Expected Result", "Status (Pass/Fail)", "Notes"
    ]
    
    # Style for headers
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'), 
        right=Side(style='thin'), 
        top=Side(style='thin'), 
        bottom=Side(style='thin')
    )

    # Write headers
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # Test Cases Data
    test_cases = [
        # 1. System Integrity
        ["TC-001", "System", "Landing Page", "Verify homepage loads correctly", "No user session", "1. Navigate to /\n2. Check header, sidebar, and editor visible", "Page loads with correct title and branding.", "", ""],
        ["TC-002", "System", "About Page", "Verify About page accessibility", "None", "1. Click 'About' in header\n2. Check content", "About page loads with accurate information.", "", ""],
        ["TC-003", "System", "Blog List", "Verify Blog listing page", "Blog posts exist in DB", "1. Click 'Blog' in header\n2. View list of posts", "Blog posts are displayed with titles and dates.", "", ""],

        # 2. Query Execution & Verification
        ["TC-004", "Execution", "Standard Question", "Run a correct query for an easy challenge", "Basics & Filtering topic selected", "1. Select 'Select All Patients'\n2. Click 'Run Query'", "Confetti animation triggers, 'Success' badge appears, results table displays.", "", "Check if z-index: 99999 works."],
        ["TC-005", "Execution", "Standard Question", "Run an incorrect query", "Basics & Filtering topic selected", "1. Enter 'SELECT 1'\n2. Click 'Run Query'", "'Incorrect' badge appears, expected solution is shown.", "", ""],
        ["TC-006", "Execution", "Playground", "Use SQL Playground mode", "None", "1. Click 'SQL Playground'\n2. Enter custom query\n3. Click 'Run Query'", "Results displayed without validation badge.", "", ""],
        ["TC-007", "Execution", "Keyboard Shortcut", "Submit query using Ctrl+Enter", "Monaco Editor has focus", "1. Edit SQL text\n2. Press Ctrl+Enter (or Cmd+Enter)", "Query execution starts immediately.", "", ""],

        # 3. Monaco Editor Features
        ["TC-008", "Editor", "Lazy Loading", "Verify aggressive lazy loading", "Fresh page load", "1. Hover over editor area\n2. Check if Monaco initializes (skeleton disappears)", "Editor loads before explicit click.", "", ""],
        ["TC-009", "Editor", "Reset", "Verify Reset Code button", "Editor has unsaved text", "1. Click 'Reset Code'\n2. Confirm dialog", "Editor content returns to starter SQL.", "", ""],
        ["TC-010", "Editor", "Resize", "Check vertical resizing", "None", "1. Drag the handle between editor and results", "Results container and editor resize smoothly.", "", ""],

        # 4. Performance & Assets
        ["TC-011", "Performance", "Self-hosting", "Verify local scripts (No CDNs)", "Developer tools open", "1. Open Network tab\n2. Search for 'tailwind', 'htmx', 'confetti'", "Assets are served from /static/ paths, not external URLs.", "", ""],
        ["TC-012", "Performance", "Lighthouse Score", "Verify Desktop performance score", "Production/Vercel preview build", "1. Run Lighthouse in Chrome (Desktop)", "Performance score should be 90 or higher.", "", ""],

        # 5. Engagement Features
        ["TC-013", "Engagement", "Pulse Button", "Analyze 'Run Query' prominence", "Page load", "1. Observe 'Run Query' button", "Button pulses gently to guide the user.", "", ""],
        ["TC-014", "Engagement", "Sidebar Expansion", "Check default sidebar state", "Fresh landing", "1. Load homepage", "First topic ('Basics & Filtering') is expanded by default.", "", ""],

        # 6. Admin & Management
        ["TC-015", "Admin", "Authentication", "Login with credentials", "/admin/login", "1. Enter username/password\n2. Click Login", "Redirects to Admin Dashboard.", "", ""],
        ["TC-016", "Admin", "Blog Creation", "Publish a new blog post", "Logged in as admin", "1. Go to New Post\n2. Fill title/slug/content\n3. Click Save", "Post appears correctly on public /blog page.", "", ""],
    ]

    # Write data with borders and alignment
    for row_idx, data in enumerate(test_cases, 2):
        for col_idx, value in enumerate(data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = thin_border
            
            # Style Category Column
            if col_idx == 2:
                cell.font = Font(bold=True)

    # Adjust column widths
    column_widths = [12, 12, 18, 25, 20, 35, 30, 15, 20]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width

    # Freeze header
    ws.freeze_panes = "A2"

    filename = "manual_testing_plan.xlsx"
    wb.save(filename)
    print(f"Created {filename} successfully.")

if __name__ == "__main__":
    create_manual_test_plan()
