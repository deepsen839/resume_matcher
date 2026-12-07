CAREERPILOT AI — SYNTHETIC DATASET

All candidate names, candidate identifiers, email addresses, skills histories and job descriptions in this package are fictional. Email addresses use the reserved example.invalid domain.

FILES
- candidates.json: 10 structured synthetic candidate profiles
- candidates.csv: same candidate data in spreadsheet-friendly form
- jobs.json: 5 synthetic job descriptions
- candidates/: 10 text CVs for testing the resume upload feature
- jobs/: 7 ready-to-send API request JSON files

HOW TO TEST CV UPLOAD
1. Start the React + FastAPI Docker Compose project.
2. Open http://localhost:3000.
3. Under Candidate profile, choose Choose CV.
4. Select a file from candidates/, e.g. C001_synthetic_cv.txt.
5. Review and correct extracted skills, experience and education.
6. Manually fill in preferred locations, notice period and work authorization.
7. Enter a job's requirements and click Evaluate eligibility.

HOW TO TEST THE API
From the project root:
curl -X POST http://localhost:3000/api/v1/eligibility/evaluate \
  -H "Content-Type: application/json" \
  --data @/path/to/01_eligible_C001_J001.json

Replace the path with one of the JSON request files under jobs/.

NOTE
The current CV parser uses heuristic text extraction. It does not perform OCR on scanned PDFs and does not infer authorization, notice period or preferred location. Review all extracted fields before evaluating.
