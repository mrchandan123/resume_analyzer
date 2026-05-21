import re
import json
import docx
import fitz
import spacy
from pdfminer.high_level import extract_text


class ResumeParser:

    def __init__(self, skills_file="skills.json"):

        # Load spaCy model
        self.nlp = spacy.load("en_core_web_sm")

        # Load skills database
        with open(skills_file, "r") as file:
            data = json.load(file)
            self.skills_db = data["skills"]

    # ---------------- PDF TEXT EXTRACTION ----------------

    def extract_text_from_pdf(self, pdf_path):

        try:
            text = extract_text(pdf_path)
            return text

        except Exception as e:
            print("PDF Extraction Error:", e)
            return ""

    # ---------------- DOCX TEXT EXTRACTION ----------------

    def extract_text_from_docx(self, docx_path):

        try:
            doc = docx.Document(docx_path)

            full_text = []

            for para in doc.paragraphs:
                full_text.append(para.text)

            return "\n".join(full_text)

        except Exception as e:
            print("DOCX Extraction Error:", e)
            return ""

    # ---------------- CLEAN TEXT ----------------

    def clean_text(self, text):

        if not text:
            return ""

        # Remove bullet symbols
        text = re.sub(r"[•●▪➢➤]", "", text)

        # Remove multiple spaces
        text = re.sub(r"[ \t]+", " ", text)

        # Remove extra new lines
        text = re.sub(r"\n+", "\n", text)

        return text.strip()

    # ---------------- EMAIL EXTRACTION ----------------

    def extract_email(self, text):

        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

        emails = re.findall(email_pattern, text)

        return list(set(emails))

    # ---------------- PHONE EXTRACTION ----------------

    def extract_phone(self, text):

        phone_pattern = r'\+?\d{10,13}'

        phones = re.findall(phone_pattern, text)

        return list(set(phones))

    # ---------------- LINK EXTRACTION ----------------

    def extract_links(self, text):

        link_pattern = r'https?://[^\s]+|www\.[^\s]+'

        links = re.findall(link_pattern, text)

        return list(set(links))

    # ---------------- SKILLS EXTRACTION ----------------

    def extract_skills(self, text):

        found_skills = []

        text_lower = text.lower()

        for skill in self.skills_db:

            if skill.lower() in text_lower:
                found_skills.append(skill)

        return list(set(found_skills))

    # ---------------- NAME EXTRACTION ----------------

    def extract_name(self, file_path):

        try:

            pdf = fitz.open(file_path)

            # Extract first page text
            first_page = pdf[0]

            text = first_page.get_text()

            text = text.replace("\n", " ").strip()

            # Process using spaCy
            doc = self.nlp(text)

            possible_names = []

            for ent in doc.ents:

                if ent.label_ == "PERSON":

                    name = ent.text.strip()

                    # Validate name
                    if (
                        len(name.split()) >= 2 and
                        len(name) < 30 and
                        not any(char.isdigit() for char in name)
                    ):

                        possible_names.append(name)

            # Return first detected valid name
            if possible_names:
                return possible_names[0]

            # Fallback
            words = text.split()

            if len(words) >= 2:
                return words[0] + " " + words[1]

        except Exception as e:

            print("Name Extraction Error:", e)

        return "Not Found"

    # ---------------- SECTION SEGMENTATION ----------------

    def segment_resume_sections(self, text):

        sections = {
            "contact_info": "",
            "summary": "",
            "experience": "",
            "education": "",
            "skills": "",
            "projects": "",
            "certifications": "",
            "languages": "",
            "other": ""
        }

        keywords = {
            "summary": ["summary", "objective", "profile"],
            "experience": ["experience", "work experience"],
            "education": ["education", "academic"],
            "skills": ["skills", "technical skills"],
            "projects": ["projects"],
            "certifications": ["certifications", "courses"],
            "languages": ["languages"]
        }

        current_section = "contact_info"

        # Split text line by line
        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if not line:
                continue

            line_lower = line.lower()

            found = False

            for section, keys in keywords.items():

                for key in keys:

                    if key in line_lower:

                        current_section = section
                        found = True
                        break

                if found:
                    break

            sections[current_section] += line + "\n"

        return sections

    # ---------------- MAIN PARSER FUNCTION ----------------

    def parse_file(self, file_path):

        text = ""

        # PDF FILE
        if file_path.lower().endswith(".pdf"):

            text = self.extract_text_from_pdf(file_path)

        # DOCX FILE
        elif file_path.lower().endswith(".docx"):

            text = self.extract_text_from_docx(file_path)

        else:

            print("Unsupported File Format")
            return None

        # Clean text
        cleaned_text = self.clean_text(text)

        # Extract information
        name = self.extract_name(file_path)

        emails = self.extract_email(cleaned_text)

        phones = self.extract_phone(cleaned_text)

        links = self.extract_links(cleaned_text)

        skills = self.extract_skills(cleaned_text)

        sections = self.segment_resume_sections(cleaned_text)

        # Final Output
        result = {
            "name": name,
            "emails": emails,
            "phone_numbers": phones,
            "links": links,
            "skills": skills,
            "sections": sections
        }

        return result


# ---------------- MAIN EXECUTION ----------------

parser = ResumeParser("skills.json")

result = parser.parse_file("my_resume.pdf")

# ---------------- PRINT OUTPUT ----------------

print("\n")
print("=" * 50)
print("RESUME DETAILS")
print("=" * 50)

# NAME
print("\nNAME:")
print(result["name"])

# EMAILS
print("\nEMAILS:")
for email in result["emails"]:
    print("-", email)

# PHONE NUMBERS
print("\nPHONE NUMBERS:")
for phone in result["phone_numbers"]:
    print("-", phone)

# LINKS
print("\nLINKS:")
for link in result["links"]:
    print("-", link)

# SKILLS
print("\nSKILLS:")
for skill in result["skills"]:
    print("-", skill)

# SECTIONS
print("\n")
print("=" * 50)
print("RESUME SECTIONS")
print("=" * 50)

for section, content in result["sections"].items():

    print(f"\n--- {section.upper()} ---")

    if content.strip():
        print(content.strip())
    else:
        print("No Data Found")