"""
Student Introduction Grading Script
Checks formatting and completeness of student introductions
"""

import re
from collections import defaultdict
from typing import List, Dict, Tuple

class IntroGrader:
    def __init__(self, content: str):
        self.content = content
        self.students = []
        self.errors = defaultdict(list)
        
    def parse_students(self):
        """Split document into individual student entries"""
        # Split by ## headers (student sections)
        sections = re.split(r'\n## ', self.content)
        
        for section in sections[1:]:  # Skip first split (template/header)
            if section.strip() and not section.startswith('DO NOT EDIT'):
                self.students.append(section)
    
    def get_student_name(self, entry: str) -> Tuple[str, str, str]:
        """Extract last name, first name, and full name from entry"""
        lines = entry.split('\n')
        if lines:
            header = lines[0].strip()
            # Try to extract Last, First MI. format
            match = re.match(r'([^,]+),\s*([^\s]+)(?:\s+([A-Z])\.)?\s*$', header)
            if match:
                last, first, mi = match.groups()
                mi = mi or ''
                full_name = f"{last.strip()}, {first.strip()} {mi}".strip()
                return last.strip(), first.strip(), full_name
        return "Unknown", "Unknown", "Unknown, Unknown"
    
    def check_animal_initials(self, entry: str, last: str, first: str) -> List[str]:
        """Check if animal name matches student initials - adjective matches first name, animal matches last name"""
        errors = []
        # Find the animal line (should have divider with spaces)
        # Divider can be || or any non-alphanumeric character
        animal_match = re.search(r'(?:\|\||[^\w\s])\s+([A-Z][a-z]+)\s+([A-Z][a-z]+)', entry)
        if animal_match:
            adj, animal = animal_match.groups()
            expected_adj_initial = first[0].upper()
            expected_animal_initial = last[0].upper()
            
            actual_adj_initial = adj[0]
            actual_animal_initial = animal[0]
            
            if actual_adj_initial != expected_adj_initial:
                errors.append(
                    f"Adjective '{adj}' should start with '{expected_adj_initial}' to match first name '{first}'"
                )
            if actual_animal_initial != expected_animal_initial:
                errors.append(
                    f"Animal '{animal}' should start with '{expected_animal_initial}' to match last name '{last}'"
                )
        else:
            errors.append("Animal name not found or incorrect format (should be: [divider] Adjective Animal with spaces)")
        
        return errors
    
    def check_header_format(self, entry: str) -> List[str]:
        """Check if header is properly formatted as 'Last, First MI.'"""
        errors = []
        lines = entry.split('\n')
        if lines:
            header = lines[0].strip()
            if not re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?,\s+[A-Z][a-z]+(?:\s+[A-Z]\.)?$', header):
                errors.append(f"Header format incorrect: '{header}' (should be: Last, First MI.)")
        return errors
    
    def check_disclaimer(self, entry: str) -> List[str]:
        """Check for disclaimer text"""
        errors = []
        if "I understand that anyone with the link can see this document" not in entry:
            errors.append("Missing disclaimer text")
        
        return errors
    
    def check_disclaimer_initials_date(self, entry: str) -> List[str]:
        """Check for initials and date in disclaimer (skipping italics check)"""
        errors = []
        
        # SKIPPING ITALICS CHECK - just check for initials and date presence
        # Accept various date formats: MM/DD/YYYY, M/D/YY, Mon DD YYYY, etc.
        # Allow optional leading dash or tilde
        date_patterns = [
            r'[-~]?\s*[A-Z]{2,4}\s+\d{1,2}/\d{1,2}/\d{2,4}',  # ABC 01/12/2026 or - ABC 1/12/26
            r'[-~]?\s*[A-Z]{2,4}\s+\d{1,2}-\d{1,2}-\d{2,4}',  # ABC 01-12-2026
            r'[-~]?\s*[A-Z]{2,4}\s+\w{3,9}\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}',  # ABC Jan 12th, 2026
            r'[-~]?\s*[A-Z]{2,4}\s+\d{4}-\d{1,2}-\d{1,2}',  # ABC 2026-01-12
        ]
        
        if not any(re.search(pattern, entry) for pattern in date_patterns):
            errors.append("Disclaimer missing initials and date (format should be: ABC [date] or - ABC [date] where date can be MM/DD/YYYY, Mon DD YYYY, etc.)")
        
        return errors
    
    def check_name_line(self, entry: str) -> List[str]:
        """Check for proper name line with nickname, divider, and animal"""
        errors = []
        # Should have: First MI. "Nickname" Last [divider] Adjective Animal
        # Divider can be any non-alphanumeric character (or || for double pipe)
        # Divider should have spaces on each side
        name_pattern = r'[A-Z][a-z]+(?:\s+[A-Z]\.)?\s+"[^"]+"\s+[A-Z][a-z]+\s+(?:\|\||[^\w\s])\s+[A-Z][a-z]+\s+[A-Z][a-z]+'
        
        if not re.search(name_pattern, entry):
            # Check if divider exists but is missing spaces
            divider_no_space = re.search(r'[A-Z][a-z]+(?:[^\w\s]|\|\|)(?![^\w])|(?<![^\w])(?:[^\w\s]|\|\|)[A-Z]', entry)
            if divider_no_space:
                errors.append("Name line divider missing spaces on one or both sides (should be: space-divider-space)")
            else:
                errors.append("Name line format incorrect (should be: First MI. \"Nickname\" Last [divider] Adjective Animal, where divider is || or any non-alphanumeric character with spaces)")
        
        return errors
    
    def check_image_and_caption(self, entry: str) -> List[str]:
        """Check for image and caption (skipping italics check)"""
        errors = []
        
        # Check for image (markdown or html)
        if not re.search(r'!\[.*?\]\(.*?\)|<img', entry):
            errors.append("Missing image")
        
        # SKIPPING ITALICS CHECK - just check for caption presence
        lines = entry.split('\n')
        has_caption = False
        for i, line in enumerate(lines):
            if re.search(r'!\[.*?\]\(.*?\)|<img', line):
                # Check if next non-empty line exists (as caption)
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if next_line:
                        has_caption = True
                break
        
        if not has_caption and re.search(r'!\[.*?\]\(.*?\)|<img', entry):
            errors.append("Missing image caption")
        
        return errors
    
    def check_required_sections(self, entry: str) -> List[str]:
        """Check for required bullet sections"""
        errors = []
        required = [
            ("Personal Background:", "Personal Background"),
            ("Professional Background:", "Professional Background"),
            ("Academic Background:", "Academic Background"),
            ("Primary Computer:", "Primary Computer"),
            ("Courses I'm Taking, & Why:", "Courses I'm Taking")
        ]
        
        for pattern, name in required:
            if pattern not in entry:
                errors.append(f"Missing required section: {name}")
            elif not re.search(rf'\*\*{re.escape(pattern)}\*\*', entry):
                errors.append(f"Section '{name}' not properly bolded")
        
        return errors
    
    def check_course_formatting(self, entry: str) -> List[str]:
        """Check course formatting: COURSEID - Course Name: reason"""
        errors = []
        
        # Find courses section
        courses_match = re.search(r'Courses I\'m Taking.*?(?=\n-|\nQuote|$)', entry, re.DOTALL)
        if courses_match:
            courses_section = courses_match.group()
            
            # Find individual course entries (sub-bullets)
            course_lines = re.findall(r'- \*\*([^:]+):\*\*', courses_section)
            
            for course in course_lines:
                # Check format: COURSEID - Course Name (no spaces in ID)
                if not re.match(r'^[A-Z]{3}\d{3}\s+-\s+[A-Z]', course):
                    # Check if it has spaces in course ID
                    if re.match(r'^[A-Z]{3}\s+\d{3}', course):
                        errors.append(f"Course ID has space: '{course}' (should be: CIS110 not CIS 110)")
                    # Check for abbreviations
                    elif re.search(r'\bIntro\b|\bPrin\b|\bComp\b', course):
                        errors.append(f"Course name abbreviated: '{course}' (use full name)")
                    else:
                        errors.append(f"Course format incorrect: '{course}'")
        
        return errors
    
    def check_honors_section(self, entry: str, is_honors: bool = False) -> List[str]:
        """Check honors-specific formatting if applicable"""
        errors = []
        
        has_honors_section = "With Regards to this Class:" in entry or "With Regards to this Course:" in entry
        
        if has_honors_section:
            # Check for proper sub-bullets
            if "It Should:" not in entry:
                errors.append("Honors section missing 'It Should:' sub-bullet")
            if "My Positive Potential is:" not in entry:
                errors.append("Honors section missing 'My Positive Potential is:' sub-bullet")
            if "My Negative Potential is:" not in entry:
                errors.append("Honors section missing 'My Negative Potential is:' sub-bullet")
        
        return errors
    
    def check_quote(self, entry: str) -> List[str]:
        """Check for quote and attribution"""
        errors = []
        
        # Look for quote pattern (in quotes)
        if not re.search(r'"[^"]+"', entry):
            errors.append("Missing quote")
        
        # Look for attribution (~ Author or - Author)
        if not re.search(r'[~-]\s*[A-Z]', entry):
            errors.append("Missing quote attribution")
        
        return errors
    
    def grade_entry(self, entry: str, previous_last_name: str = None) -> Dict[str, List[str]]:
        """Grade a single student entry"""
        last, first, full_name = self.get_student_name(entry)
        errors = {}
        
        # Check in order of appearance in document
        # 1. Check alphabetization (if we have a previous entry)
        if previous_last_name:
            if last.lower() < previous_last_name.lower():
                errors['Alphabetization'] = [f"Entry for '{last}' comes after '{previous_last_name}' but should come before alphabetically"]
        
        errors['Header Format'] = self.check_header_format(entry)
        errors['Disclaimer'] = self.check_disclaimer(entry)
        # SKIPPING: errors['Disclaimer Initials/Date'] = self.check_disclaimer_initials_date(entry)
        errors['Name Line'] = self.check_name_line(entry)
        errors['Animal Initials'] = self.check_animal_initials(entry, last, first)
        # SKIPPING: errors['Image & Caption'] = self.check_image_and_caption(entry)
        errors['Required Sections'] = self.check_required_sections(entry)
        errors['Course Formatting'] = self.check_course_formatting(entry)
        errors['Honors Section'] = self.check_honors_section(entry)
        errors['Quote'] = self.check_quote(entry)
        
        # Remove empty error lists
        errors = {k: v for k, v in errors.items() if v}
        
        return {
            'name': full_name,
            'last': last,
            'first': first,
            'errors': errors
        }
    
    def generate_report(self) -> str:
        """Generate a grading report for all students"""
        self.parse_students()
        
        results = []
        previous_last_name = None
        
        for entry in self.students:
            result = self.grade_entry(entry, previous_last_name)
            results.append(result)
            previous_last_name = result['last']
        
        # Sort by last name for the report
        results.sort(key=lambda x: (x['last'], x['first']))
        
        # Generate report
        report = "="* 80 + "\n"
        report += "STUDENT INTRODUCTION GRADING REPORT\n"
        report += "=" * 80 + "\n\n"
        
        perfect_count = 0
        error_count = 0
        
        for result in results:
            if not result['errors']:
                perfect_count += 1
                report += f"✓ {result['name']}: PERFECT - No errors found!\n\n"
            else:
                error_count += 1
                report += f"✗ {result['name']}:\n"
                for category, errors in result['errors'].items():
                    report += f"  [{category}]\n"
                    for error in errors:
                        report += f"    - {error}\n"
                report += "\n"
        
        report += "=" * 80 + "\n"
        report += f"SUMMARY: {perfect_count} perfect, {error_count} with errors, {len(results)} total\n"
        report += "=" * 80 + "\n"
        
        return report


def main():
    """Main function to run the grader"""
    import sys
    
    # Read input file
    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        filename = "readingintros.md"
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: Could not find file '{filename}'")
        sys.exit(1)
    
    # Grade the document
    grader = IntroGrader(content)
    report = grader.generate_report()
    
    # Output report
    print(report)
    
    # Also save to file
    output_file = filename.replace('.md', '_grading_report.txt')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\nReport saved to: {output_file}")


if __name__ == "__main__":
    main()
