# Simple grading script for first 10 students (no italics checks)

$content = Get-Content "first10_intro_content.txt" -Raw

# Split by ## headers
$sections = $content -split '\n## '

$line = "=" * 80
Write-Host $line
Write-Host "STUDENT INTRODUCTION GRADING REPORT (First 10 - No Italics Checks)"
Write-Host $line
Write-Host ""

$studentCount = 0
$perfectCount = 0
$errorCount = 0

foreach ($section in $sections) {
    if ($section.Trim() -eq "" -or $section -match "^DO NOT EDIT") {
        continue
    }
    
    $studentCount++
    if ($studentCount -gt 10) { break }
    
    $lines = $section -split '\n'
    $header = $lines[0].Trim()
    
    Write-Host "Student $studentCount : $header"
    $dash = "-" * 40
    Write-Host $dash
    
    $errors = @()
    
    # Check header format (Last, First MI.)
    if ($header -notmatch '^[A-Z][a-z]+(\s+[A-Z][a-z]+)?,\s+[A-Z][a-z]+(\s+[A-Z]\.)?$') {
        $errors += "Header format incorrect (should be: Last, First MI.)"
    }
    
    # Check for disclaimer
    if ($section -notmatch "I understand that") {
        $errors += "Missing disclaimer text"
    }
    
    # Check for name line with animal (skip italics)
    # Looking for: Name || Animal or Name ~ Animal etc
    if ($section -notmatch '[A-Z][a-z]+.*?(\|\||~|–|-)[^A-Z]*[A-Z][a-z]+\s+[A-Z][a-z]+') {
        $errors += "Name line with animal not found or incorrect format"
    }
    
    # Check for required sections (bolded in markdown would be **text** but we're in plain text)
    $requiredSections = @(
        "Personal Background:",
        "Professional Background:",
        "Academic Background:",
        "Primary Computer:",
        "Courses I'm Taking"
    )
    
    foreach ($reqSection in $requiredSections) {
        if ($section -notmatch [regex]::Escape($reqSection)) {
            $errors += "Missing required section: $reqSection"
        }
    }
    
    # Check for quote (text in quotes)
    if ($section -notmatch '"[^"]+"') {
        $errors += "Missing quote"
    }
    
    # Check for quote attribution (~ or -)
    if ($section -notmatch '[~-]\s*[A-Z]') {
        $errors += "Missing quote attribution"
    }
    
    # Display results
    if ($errors.Count -eq 0) {
        Write-Host "PERFECT - No errors found!" -ForegroundColor Green
        $perfectCount++
    } else {
        Write-Host "Found $($errors.Count) error(s):" -ForegroundColor Yellow
        foreach ($error in $errors) {
            Write-Host "  - $error" -ForegroundColor Yellow
        }
        $errorCount++
    }
    
    Write-Host ""
}

Write-Host $line
Write-Host "SUMMARY: $perfectCount perfect, $errorCount with errors, $studentCount total"
Write-Host $line
