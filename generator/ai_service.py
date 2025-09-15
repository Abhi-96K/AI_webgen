import os, zipfile
from openai import OpenAI
from django.conf import settings
from pathlib import Path

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)

def generate_website_code(prompt: str) -> str:
    """
    Uses OpenAI to generate HTML/CSS/JS code for a website.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",   # lightweight model good for code generation
            messages=[
                {"role": "system", "content": "You are a web generator that creates HTML, CSS, and JavaScript code."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )

        code = response.choices[0].message.content
        return code

    except Exception as e:
        return f"Error: {str(e)}"



def save_website_as_zip(site_obj, code: str):
    """
    Save the generated HTML/CSS/JS code into a zip file and attach to GeneratedSite.
    """
    site_dir = Path(settings.MEDIA_ROOT) / "sites"
    site_dir.mkdir(parents=True, exist_ok=True)

    # Define paths
    html_path = site_dir / f"site_{site_obj.id}.html"
    zip_path = site_dir / f"site_{site_obj.id}.zip"

    # Save HTML
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(code)

    # Zip it
    with zipfile.ZipFile(zip_path, "w") as zipf:
        zipf.write(html_path, arcname=f"site_{site_obj.id}.html")

    # Save file reference to DB
    site_obj.generated_code = code
    site_obj.generated_file.name = f"sites/site_{site_obj.id}.zip"
    site_obj.status = "completed"
    site_obj.save()
