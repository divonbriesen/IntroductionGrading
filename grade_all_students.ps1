# Grade all students from Google Doc - Alphabetical report with bullet list errors

$docContent = @"
## Meeks, Daniel K.

I understand that what I put here is publicly available on the web and I won't put anything here I don't want the public to see. - DKM Jan 18th 2026

Daniel Kent Meeks ~ Doubtful Mammoth

## Aliyev, Seyfatdin K.

I understand that anyone with the link can see this document, and will only put things here that I'm comfortable with others seeing. - Ska 1/20/26

Seyfatdin Aliyev || Supportive Alligator

At Layaly Cafe & Hookah Lounge, Nov 2025

I go by Seyfat (Say-Fat) and I'm from Russia but of Turkish origin. I enjoy all kinds of sports but my favorites would be wrestling, judo, and mma. I currently work for myself as a freight broker in the logistics industry. I also love traveling and trying out new spots with the people I love.

●Personal Background:I was born in Krasnodar, Russia but I'm Turkish. I grew up in Denver, Colorado till about the age of 10 which is when I moved here.
●Professional Background: I work as a Freight Broker for my own Brokerage where I connect businesses needing to ship goods (shippers) with trucking companies (carriers). I arrange the transport without owning the trucks myself.
●Academic Background: My Major is going to be in Finance since I think it will help me the most with my goals. It's currently my first year here at CPCC.
●Primary Computer: HP or IMAC, google doc, and my work place is usually in my office.
●Courses I'm Taking, & Why:
○CIS110H - Introduction to Computers: Required for my major
○MAT152- Statistical Methods I: Required for my major
○ENG112- Writing/ Research: Required for my major
○ACA122 - College Transfer Success: Required for my major

"To be yourself in a world that is constantly trying to make you something else is the greatest accomplishment."
~ Ralph Waldo Emerson

## Aguilar, Sofia

I understand that anyone with the link can see this document, and will only put things here that I'm comfortable with others seeing. - DsA 1/12/26

Sofia Aguilar || Sparkly Anaconda

At Jetton park in 2025 with partner

●Personal Background: I was born in California, raised most of my life in North Carolina over 17 years. I spend most of my time watching sports, mostly football (Go patriots) or going on walks when it's cooler outside. I have 6 yorkie dogs, currently 2 girls and 4 boys.
●Professional Background: I work in a grocery store and have been working there for a year and a half. I deal with customers and help them check out with their groceries. I babysat toddlers for most of my teen years.
●Academic Background: My major is speech-language pathology and currently in school to get my associates. After I get my associates I want to transfer to UNCC for my bachelor's degree and after I get my masters. I am now seeking to get an internship over the summer to boost my resume.
●Primary Computer: Macbook, google doc, Outlook and my workspace is my bedroom.
●Courses I'm Taking, & Why:
○CRS110 - Introduction to Computers: Required for my major
○PSY241- Developmental Psychology: Required for my major
○ENG112- Writing/ Research: Required for my major

●Funny/Interesting Item to Remember Me by: I have double jointed knees!
●This Course Should: This course should allow me to gain knowledge on more computers and open me to learn things I had no idea how to do before this class.
●My positive Potential: That I can learn computer skills for my major for when I graduate I am more knowledgeable to help with key opponents in the work field.
●My Negative Potential: That technology isn't my best suit but I am open to learning more in this class and to benefit me for the future.

"Do the best you can until you know better"
  ~ Maya Angelou
"@

# Split content by ## headers
$entries = $docContent -split '(?=^## (?!$))' | Where-Object { $_ -match '\S' }

# Store results with last name for sorting
$results = @()

foreach ($entry in $entries) {
    $entry = $entry.Trim()
    if ($entry -notmatch '##\s+(.+)') { continue }
    
    $headerLine = $matches[1].Trim()
    $errors = @()
    
    # Extract last name for sorting
    $lastName = ""
    if ($headerLine -match '^([A-Za-z]+),') {
        $lastName = $matches[1]
    } elseif ($headerLine -match '^([A-Za-z\s]+?)(?:\s|$)') {
        # For names like "Dillard, Aundray" or just first/last
        $lastName = ($headerLine -split '\s+')[0] -replace '[,.]', ''
    }
    
    # Check header format
    if ($headerLine -notmatch '^[A-Z][a-z]+(\s+[A-Z][a-z]+)?,\s+[A-Z][a-z]+(\s+[A-Z]\.)?$') {
        $errors += "Header format incorrect (should be: Last, First MI.)"
    }
    
    # Check for disclaimer
    if ($entry -notmatch 'I (understand|acknowledge).*public') {
        $errors += "Missing disclaimer text"
    }
    
    # Check for name line with animal
    if ($entry -notmatch '\w+\s+\w+\s*[|~]\s*\w+\s+\w+') {
        $errors += "Missing name line with animal (e.g., Name | Animal or Name ~ Animal)"
    }
    
    # Check required sections
    $requiredSections = @(
        @{ Pattern = 'Personal Background:'; Name = 'Personal Background:' },
        @{ Pattern = 'Professional Background:'; Name = 'Professional Background:' },
        @{ Pattern = 'Academic Background:'; Name = 'Academic Background:' },
        @{ Pattern = 'Primary Computer'; Name = 'Primary Computer:' },
        @{ Pattern = 'Courses.*Taking.*Why'; Name = 'Courses I''m Taking' }
    )
    
    foreach ($section in $requiredSections) {
        if ($entry -notmatch $section.Pattern) {
            $errors += "Missing required section: $($section.Name)"
        }
    }
    
    # Check for quote
    if ($entry -notmatch '([""''"]).+\1\s*[-~]\s*\w+' -and $entry -notmatch '[-~]\s*\w+.*\s+([""''"]).+\1') {
        $errors += "Missing quote with attribution"
    }
    
    $results += [PSCustomObject]@{
        LastName = $lastName
        HeaderLine = $headerLine
        ErrorCount = $errors.Count
        Errors = $errors
    }
}

# Sort alphabetically by last name
$results = $results | Sort-Object LastName

# Generate report
Write-Host ""
Write-Host "=" * 80
Write-Host "STUDENT INTRODUCTION GRADING REPORT"
Write-Host "Alphabetical by Last Name"
Write-Host "=" * 80
Write-Host ""

foreach ($result in $results) {
    Write-Host "$($result.HeaderLine)"
    Write-Host ("-" * 80)
    
    if ($result.Errors.Count -eq 0) {
        Write-Host "  ✓ No errors found"
    } else {
        foreach ($error in $result.Errors) {
            Write-Host "  • $error"
        }
    }
    Write-Host ""
}

$perfectCount = ($results | Where-Object { $_.ErrorCount -eq 0 }).Count
$errorCount = ($results | Where-Object { $_.ErrorCount -gt 0 }).Count
$totalCount = $results.Count

Write-Host "=" * 80
Write-Host "SUMMARY: $perfectCount perfect, $errorCount with errors, $totalCount total"
Write-Host "=" * 80
