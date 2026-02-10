#!/usr/bin/env python3
"""
Generate optimized title tags and meta descriptions based on crawled page content.
Uses content analysis and SEO best practices to create detailed, keyword-rich tags.
"""

import json
import re
import pandas as pd
from urllib.parse import urlparse

BRAND = "Evident Scientific"
BRAND_SHORT = "Evident"


def clean_text(text):
    """Clean extracted text for processing."""
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_specimen_name(url, h1):
    """Extract a clean specimen name from URL slug or H1."""
    path = urlparse(url).path
    slug = path.rstrip("/").split("/")[-1]
    # Remove common suffixes
    slug = re.sub(r"(exlarge|large|1large|40xlarge|20xlarge)$", "", slug, flags=re.I)
    # Convert camelCase/slug to readable
    name = re.sub(r"([a-z])([A-Z])", r"\1 \2", slug)
    name = name.replace("-", " ").replace("_", " ").title()
    # Prefer H1 if it's clean and not too long
    if h1 and len(h1) < 60 and h1 != "Articles":
        return h1
    return name


def extract_author_info(content, author_name=""):
    """Extract author role/specialty from content."""
    # Look for "Role, Department" pattern that precedes the author name
    # Pattern: role text appears before the person's name in the content
    role_patterns = [
        r"((?:Senior |Global |Lead )?Application Specialist(?:,\s*[A-Za-z &\-]+)?)",
        r"((?:Senior |Global |Lead )?Product and Application(?:s)? Engineer(?:,\s*[A-Za-z &\-]+)?)",
        r"(Global Product Manager(?:,\s*[A-Za-z &\-]+)?)",
        r"((?:Senior |Global |Lead )?Product Manager(?:,\s*[A-Za-z &\-]+)?)",
        r"((?:Senior |Global |Lead )?Regional Sales Manager(?:,\s*[A-Za-z &\-]+)?)",
        r"((?:Senior |Global |Lead )?Marketing Manager(?:,\s*[A-Za-z &\-]+)?)",
        r"(Business Development Manager(?:,\s*[A-Za-z &\-]+)?)",
    ]
    first_name = author_name.split()[0] if author_name else ""
    for pat in role_patterns:
        m = re.search(pat, content, re.I)
        if m:
            role = m.group(1).strip().rstrip(",. ")
            # Remove trailing author name if captured
            if first_name and first_name in role:
                role = role[:role.index(first_name)].strip().rstrip(",. ")
            if len(role) > 55:
                role = role[:52] + "..."
            if role:
                return role
    return "Microscopy Expert"


def get_technique_name(url):
    """Extract the microscopy technique from URL path."""
    technique_map = {
        "fluorescence": "Fluorescence Microscopy",
        "confocal": "Confocal Microscopy",
        "dic": "DIC Microscopy",
        "polarized": "Polarized Light Microscopy",
        "phasecontrast": "Phase Contrast Microscopy",
        "darkfield": "Dark Field Microscopy",
        "rheinberg": "Rheinberg Illumination",
        "nearfield": "Near-Field Microscopy",
        "oblique": "Oblique Illumination",
        "tirf": "TIRF Microscopy",
    }
    path = urlparse(url).path.lower()
    for key, name in technique_map.items():
        if key in path:
            return name
    return "Microscopy"


def generate_title_and_description(data):
    """Generate optimized title and meta description for a single page."""
    url = data["url"]
    h1 = clean_text(data["h1"])
    content = clean_text(data["content_preview"])
    current_title = clean_text(data["current_title"])
    h2s = data["h2s"]
    category = categorize_url(url)

    title = ""
    description = ""

    # ============================================================
    # IMAGE GALLERY - PLANT SPECIMENS
    # ============================================================
    if category == "image_plant":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Microscope Image | Plant Cell Microscopy"
        if len(title) > 60:
            title = f"{specimen} Microscopy Image | Plant Biology"
        if len(title) > 60:
            title = f"{specimen} Under the Microscope | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"View a detailed microscope image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore plant anatomy and cellular structure in our microscopy image gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - POLARIZED LIGHT
    # ============================================================
    elif category == "image_polarized":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} in Polarized Light | Microscopy Image"
        if len(title) > 60:
            title = f"{specimen} | Polarized Light Microscopy"
        if len(title) > 60:
            title = f"{specimen} Polarized Light Image"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Polarized light microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Browse our polarized light microscopy gallery at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - POLARIZED INDEX PAGES
    # ============================================================
    elif category == "image_polarized_index":
        slug = urlparse(url).path.rstrip("/").split("/")[-1]
        sub = slug.replace("-", " ").title()
        title = f"Polarized Light Microscopy: {sub} Gallery | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"Polarized Light: {sub} Image Gallery"
        description = f"Browse polarized light microscopy images of {sub.lower()} specimens. High-quality photomicrographs for research, education, and identification."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - ABRAMOWITZ COLLECTION
    # ============================================================
    elif category == "image_abramowitz":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Microscope Image | Abramowitz Collection"
        if len(title) > 60:
            title = f"{specimen} | Microscopy Image Gallery"
        if len(title) > 60:
            title = f"{specimen} Microscopy Image | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Microscope image of {specimen.lower()} from the Abramowitz collection. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Part of the {BRAND} microscopy image gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - RAT BRAIN
    # ============================================================
    elif category == "image_ratbrain":
        specimen = extract_specimen_name(url, h1)
        title = f"Rat Brain {specimen} | Fluorescence Microscopy Image"
        if len(title) > 60:
            title = f"Rat Brain: {specimen} | Microscopy Image"
        if len(title) > 60:
            title = f"Rat Brain {specimen} Microscope Image"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Fluorescence microscopy image of the rat brain {specimen.lower()} region. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore detailed neuroanatomy in our rat brain image gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - FLUORESCENCE
    # ============================================================
    elif category == "image_fluorescence":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Fluorescence Microscopy Image | Gallery"
        if len(title) > 60:
            title = f"{specimen} | Fluorescence Microscopy Image"
        if len(title) > 60:
            title = f"{specimen} Fluorescence Image | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Fluorescence microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Part of the {BRAND} fluorescence microscopy gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - DIC (Differential Interference Contrast)
    # ============================================================
    elif category == "image_dic":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} DIC Microscopy Image | {BRAND_SHORT} Gallery"
        if len(title) > 60:
            title = f"{specimen} | DIC Microscopy Image"
        if len(title) > 60:
            title = f"{specimen} DIC Image | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Differential interference contrast (DIC) microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Browse the DIC microscopy gallery at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - DARK FIELD
    # ============================================================
    elif category == "image_darkfield":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Dark Field Microscopy Image | Gallery"
        if len(title) > 60:
            title = f"{specimen} | Dark Field Microscopy Image"
        if len(title) > 60:
            title = f"{specimen} Dark Field Image | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Dark field microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore dark field microscopy specimens in our gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - PHASE CONTRAST
    # ============================================================
    elif category == "image_phase":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Phase Contrast Microscopy Image | Gallery"
        if len(title) > 60:
            title = f"{specimen} | Phase Contrast Microscopy"
        if len(title) > 60:
            title = f"{specimen} Phase Contrast Image"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Phase contrast microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" View phase contrast specimens in our microscopy gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY - BRIGHTFIELD
    # ============================================================
    elif category == "image_brightfield":
        specimen = extract_specimen_name(url, h1)
        title = f"{specimen} Brightfield Microscopy Image | Gallery"
        if len(title) > 60:
            title = f"{specimen} | Brightfield Microscopy Image"
        if len(title) > 60:
            title = f"{specimen} Brightfield Image"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Brightfield microscopy image of {specimen.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Browse brightfield specimens at high magnification in our gallery."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # IMAGE GALLERY INDEX PAGES
    # ============================================================
    elif category == "image_gallery":
        title = f"{h1 or 'Digital Image Galleries'} | {BRAND} Microscopy"
        if len(title) > 60:
            title = f"{h1} | {BRAND_SHORT} Microscopy"
        if len(title) > 60:
            title = f"{h1} | Microscopy Gallery"

        description = f"Browse {BRAND}'s collection of microscopy images. {content[:100]}"
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # VIDEO GALLERY
    # ============================================================
    elif category == "video_gallery":
        slug = urlparse(url).path.rstrip("/").split("/")[-1]
        if slug == "video-gallery":
            title = f"Microscopy Video Gallery | {BRAND} Resource Center"
            description = f"Watch microscopy videos of live specimens, protozoa, and more. {BRAND}'s digital video gallery features animated microscopy specimens for research and education."
        else:
            specimen = slug.replace("-", " ").title()
            title = f"{specimen} Microscopy Video | {BRAND} Video Gallery"
            description = f"Watch microscopy video of {specimen.lower()}. Animated video captured through the microscope at {BRAND}'s resource center."
        if len(title) > 60:
            title = title.replace(f" | {BRAND} Resource Center", f" | {BRAND_SHORT}")
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # AUTHOR PAGES
    # ============================================================
    elif category == "author":
        name = extract_specimen_name(url, h1)
        if name == "Articles":
            # Fallback to URL slug
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            name = slug.replace("-", " ").title()
        role = extract_author_info(content, name)
        # For titles, use a shorter role description with title case
        short_role = role.split(",")[0].strip() if "," in role else role
        # Title-case but keep small words lowercase
        words = short_role.split()
        small_words = {"a", "an", "the", "and", "or", "of", "for", "in", "on", "at", "to"}
        cased = [words[0].title()] + [w if w.lower() in small_words else w.title() for w in words[1:]]
        short_role = " ".join(cased)
        title = f"{name}, {short_role} | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{name} | {short_role} | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{name} | {BRAND_SHORT} Microscopy Expert"
        if len(title) > 60:
            title = f"{name} | {BRAND_SHORT} Author Profile"

        # Build a clean bio description
        article = "an" if role[0].lower() in "aeiou" else "a"
        description = f"{name} is {article} {role.lower()} at {BRAND}. "
        if content:
            # Extract a clean bio sentence
            sentences = re.split(r'(?<=[.!?])\s+', content)
            for sent in sentences:
                # Skip sentences that just state the role
                if name.split()[0] in sent and ("earned" in sent.lower() or "holds" in sent.lower() or "specializ" in sent.lower() or "focus" in sent.lower()):
                    clean_sent = sent.strip()
                    if len(clean_sent) > 20:
                        description += clean_sent
                        break
            else:
                # Fallback: use first substantive content
                bio = content
                for r in [role, name]:
                    bio = bio.replace(r, "").strip()
                bio = re.sub(r"^\s*[,.:]\s*", "", bio).strip()
                bio = re.sub(r"^is\s+(the|a|an)\s+", "", bio).strip()
                if bio and len(bio) > 20:
                    # Capitalize first letter
                    bio = bio[0].upper() + bio[1:] if bio else bio
                    bio_snippet = bio[:90].rsplit(" ", 1)[0]
                    description += bio_snippet
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Read articles and insights on microscopy and scientific imaging."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # TUTORIALS
    # ============================================================
    elif category == "tutorial":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        # Detect tutorial sub-type from URL
        path = urlparse(url).path.lower()
        sub_type = ""
        if "/aberrations/" in path:
            sub_type = "Optical Aberration"
        elif "/lasers/" in path:
            sub_type = "Laser"
        elif "/kohler/" in path:
            sub_type = "Köhler Illumination"
        elif "/digital-imaging/processing/" in path:
            sub_type = "Image Processing"
        elif "/digital-imaging/" in path:
            sub_type = "Digital Imaging"
        elif "/photomicrography/" in path:
            sub_type = "Photomicrography"
        elif "/polarizedlight/" in path:
            sub_type = "Polarized Light"
        elif "/imageformation/" in path:
            sub_type = "Image Formation"
        elif "/humanvision/" in path:
            sub_type = "Human Vision"
        elif "/prismsandbeamsplitters/" in path:
            sub_type = "Optics"
        elif "/primarycolors/" in path:
            sub_type = "Color Theory"
        elif "/reflection/" in path:
            sub_type = "Light Reflection"
        elif "/refraction/" in path:
            sub_type = "Light Refraction"
        elif "/mirrors/" in path:
            sub_type = "Mirror Optics"
        elif "/lenses/" in path:
            sub_type = "Lens Optics"
        elif "/components/" in path:
            sub_type = "Microscope Components"
        elif "/microscopy/" in path:
            sub_type = "Microscopy Basics"
        elif "/nearfield/" in path:
            sub_type = "Near-Field Microscopy"
        elif "/mtf/" in path:
            sub_type = "Modulation Transfer Function"
        elif "/dic/" in path:
            sub_type = "DIC Microscopy"
        elif "/phasecontrast/" in path:
            sub_type = "Phase Contrast"
        elif "/leds/" in path:
            sub_type = "LED Illumination"
        elif "/filters/" in path:
            sub_type = "Optical Filters"
        elif "/contrast/" in path:
            sub_type = "Contrast Methods"
        elif "/infinityoptics/" in path:
            sub_type = "Infinity Optics"
        elif "/video/" in path:
            sub_type = "Video Microscopy"

        if sub_type:
            title = f"{topic} Tutorial: {sub_type} | {BRAND_SHORT}"
        else:
            title = f"{topic} Interactive Tutorial | Microscopy"
        if len(title) > 60:
            title = f"{topic} Tutorial | {BRAND_SHORT} Microscopy"
        if len(title) > 60:
            title = f"{topic} | Microscopy Tutorial"
        if len(title) > 60:
            title = f"{topic} Tutorial | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Tutorial"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Interactive microscopy tutorial on {topic.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Learn microscopy concepts through interactive demonstrations at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - TECHNIQUES
    # ============================================================
    elif category == "technique":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        technique = get_technique_name(url)
        # Avoid redundancy when topic already contains the technique name
        if technique.lower().replace(" microscopy", "") in topic.lower():
            title = f"{topic} Guide | Techniques & Applications"
        else:
            title = f"{topic} Guide | {technique} | {BRAND_SHORT}"
        if len(title) > 60:
            if technique.lower().replace(" microscopy", "") in topic.lower():
                title = f"{topic} | Techniques & Applications"
            else:
                title = f"{topic} | {technique} Guide"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Microscopy Guide"
        if len(title) > 60:
            title = f"{topic} | Microscopy Techniques"

        first_sentence = content.split(".")[0] + "." if content else ""
        if technique.lower().replace(" microscopy", "") in topic.lower():
            description = f"Comprehensive guide to {topic.lower()}: techniques, applications, and principles. {first_sentence}"
        else:
            description = f"Comprehensive guide to {topic.lower()} in {technique.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Learn key concepts and applications at {BRAND}'s microscopy resource center."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - ANATOMY
    # ============================================================
    elif category == "anatomy":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} | Microscope Anatomy Guide | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} | Microscope Components Guide"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Microscopy Guide"
        if len(title) > 60:
            title = f"Microscope {topic} Guide | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Learn about {topic.lower()} in microscope design and optics. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore microscope anatomy and components at {BRAND}'s knowledge hub."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - LIGHT AND COLOR
    # ============================================================
    elif category == "light_color":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} in Microscopy | Light & Color Guide"
        if len(title) > 60:
            title = f"{topic} | Light & Color in Microscopy"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Optics Guide"
        if len(title) > 60:
            title = f"{topic} | Microscopy Optics"

        first_sentence = content.split(".")[0] + "." if content else ""
        topic_for_desc = re.sub(r"^introduction to\s+", "", topic.lower(), flags=re.I)
        description = f"Learn about {topic_for_desc} and their role in microscopy and optics. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore light and color concepts for microscopy at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - DIGITAL IMAGING CONCEPTS
    # ============================================================
    elif category == "digital_concept":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} in Digital Microscopy | Imaging Concepts"
        if len(title) > 60:
            title = f"{topic} | Digital Microscopy Imaging"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Digital Imaging"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Learn about {topic.lower()} in digital microscopy imaging. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Master digital imaging concepts for microscopy at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - DIGITAL IMAGING (General)
    # ============================================================
    elif category == "digital_imaging":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} | Digital Microscopy Guide | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} | Digital Microscopy Imaging"
        if len(title) > 60:
            title = f"{topic} Guide | {BRAND_SHORT} Imaging"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Guide to {topic.lower()} for digital microscopy. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Explore digital imaging systems and techniques at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - PHOTOMICROGRAPHY
    # ============================================================
    elif category == "photomicrography":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        if "photomicrograph" in topic.lower():
            title = f"{topic} Guide | Microscopy Imaging | {BRAND_SHORT}"
        else:
            title = f"{topic} Guide | Photomicrography | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} | Photomicrography Guide"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Photomicrography"

        first_sentence = content.split(".")[0] + "." if content else ""
        if "photomicrograph" in topic.lower():
            description = f"Complete guide to photomicrography for microscopy: techniques, equipment, and best practices. {first_sentence}"
        else:
            description = f"Photomicrography guide covering {topic.lower()}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Learn photomicrography techniques and best practices at {BRAND}."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB - RESOURCES/LINKS
    # ============================================================
    elif category == "resource_links":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} Resources | Microscopy Links | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} | Microscopy Web Resources"
        if len(title) > 60:
            title = f"Microscopy {topic} Resources"

        topic_lower = topic.lower()
        if "resource" in topic_lower or "listing" in topic_lower:
            description = f"Curated collection of {topic_lower} for microscopy professionals and students. Find links, references, and tools for microscopy research and education."
        else:
            description = f"Curated {topic_lower} resources for microscopy professionals and students. Find links, references, and tools for {topic_lower} in microscopy."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # VIRTUAL MICROSCOPE
    # ============================================================
    elif category == "virtual_microscope":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"Virtual {topic} Microscope | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"{topic} Virtual Microscope | {BRAND_SHORT}"
        if len(title) > 60:
            title = f"Virtual {topic} | Microscopy"

        description = f"Explore {topic.lower()} with {BRAND}'s virtual microscope. Interactive simulation for learning microscopy techniques, optics, and imaging principles."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # KNOWLEDGE HUB INDEX
    # ============================================================
    elif category == "knowledge_hub":
        title = f"Microscopy Knowledge Hub | {BRAND} Learning Center"
        if len(title) > 60:
            title = f"Microscopy Knowledge Hub | {BRAND_SHORT}"
        description = f"Explore {BRAND}'s comprehensive microscopy knowledge hub. Learn about techniques, optics, digital imaging, and microscope anatomy through guides and tutorials."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # LEGAL PAGES
    # ============================================================
    elif category == "legal":
        # For legal pages, prefer current title over H1 (H1 is often generic like "Introduction")
        topic = current_title if current_title and current_title.lower() not in ("introduction",) else h1
        if not topic or topic.lower() == "introduction":
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()
        # Remove existing brand suffix if present
        topic = re.sub(r"\s*\|\s*Evident\s*$", "", topic, flags=re.I).strip()

        title = f"{topic} | {BRAND}"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT}"

        description = f"Read {BRAND}'s {topic.lower()}. Learn how we handle your data, our terms, and our commitment to transparency and compliance."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # SUPPORT PAGES
    # ============================================================
    elif category == "support":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        # Avoid brand redundancy if topic already contains brand name
        if "evident" in topic.lower():
            title = f"{topic} | Microscopes & Imaging Systems"
            if len(title) > 60:
                title = f"{topic} | Microscopy Help Center"
        else:
            title = f"{topic} | {BRAND} Microscopy Support"
            if len(title) > 60:
                title = f"{topic} | {BRAND_SHORT} Support"
        if len(title) > 60:
            title = f"{topic} | Microscope Support"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"{topic} for {BRAND} microscopes and imaging systems. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Get help with service, warranties, manuals, and technical support."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # LANDING / PRODUCT PAGES
    # ============================================================
    elif category in ("landing", "product", "oem"):
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()
        # Truncate very long H1s to a clean keyword phrase
        if len(topic) > 40:
            # Try to use the current title if shorter and meaningful
            if current_title and len(current_title) < len(topic) and len(current_title) > 5:
                topic = re.sub(r"\s*\|\s*.*$", "", current_title).strip()
            else:
                topic = topic[:37].rsplit(" ", 1)[0]

        title = f"{topic} | {BRAND} Microscopy Solutions"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Solutions"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Microscopy"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"Discover {topic} from {BRAND}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Advanced microscopy and imaging solutions for life science and industrial applications."
            if len(description) > 160:
                description = description[:157] + "..."

    # ============================================================
    # WEBINARS
    # ============================================================
    elif category == "webinars":
        title = f"Microscopy Webinars & Online Events | {BRAND_SHORT}"
        description = f"Join {BRAND}'s microscopy webinars and online events. Learn from experts about imaging techniques, new products, and applications in life science and industry."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # NEWS
    # ============================================================
    elif category == "news":
        title = f"Microscopy News & Updates | {BRAND}"
        if len(title) > 60:
            title = f"Latest News | {BRAND} Microscopy"
        description = f"Stay up to date with the latest news from {BRAND}. Product announcements, research highlights, events, and industry updates in microscopy and imaging."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # LOCATIONS
    # ============================================================
    elif category == "locations":
        title = f"Global Locations & Offices | {BRAND}"
        if len(title) > 60:
            title = f"Locations & Contact | {BRAND_SHORT}"
        description = f"Find {BRAND} offices and locations worldwide. Contact our sales, service, and support teams for microscopy solutions near you."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # DOWNLOADS
    # ============================================================
    elif category == "downloads":
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} Downloads | {BRAND} Microscopy"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Downloads"

        description = f"Download {topic.lower()} for {BRAND} microscopes and imaging systems. Access product documentation, software, and technical resources."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # LEARN / INSIGHTS
    # ============================================================
    elif category in ("learn", "insights"):
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        if category == "learn":
            title = f"Learn Microscopy | {BRAND} Education Center"
            if len(title) > 60:
                title = f"Learn Microscopy | {BRAND_SHORT}"
            description = f"Explore {BRAND}'s learning center for microscopy education. Guides, tutorials, and resources for researchers, students, and professionals."
        else:
            title = f"Microscopy Insights & Articles | {BRAND_SHORT}"
            description = f"Read expert insights and articles on microscopy from {BRAND}. Stay informed about techniques, applications, and advances in scientific imaging."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # RESOURCE CENTER
    # ============================================================
    elif category == "resource_center":
        topic = h1 if h1 else current_title
        if not topic:
            topic = "Microscopy Resource Center"

        title = f"{topic} | {BRAND} Microscopy Education"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT} Microscopy"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT}"

        description = f"Explore {BRAND}'s {topic.lower()} for microscopy education. Tutorials, image galleries, knowledge articles, and interactive tools for researchers and students."
        if len(description) > 160:
            description = description[:157] + "..."

    # ============================================================
    # FALLBACK
    # ============================================================
    else:
        topic = h1 if h1 else current_title
        if not topic:
            slug = urlparse(url).path.rstrip("/").split("/")[-1]
            topic = slug.replace("-", " ").replace("_", " ").title()

        title = f"{topic} | {BRAND} Microscopy"
        if len(title) > 60:
            title = f"{topic} | {BRAND_SHORT}"

        first_sentence = content.split(".")[0] + "." if content else ""
        description = f"{topic} at {BRAND}. {first_sentence}"
        if len(description) > 160:
            description = description[:157] + "..."
        if len(description) < 120:
            description += f" Resources for microscopy professionals and researchers."
            if len(description) > 160:
                description = description[:157] + "..."

    # Final safety truncation
    if len(title) > 65:
        title = title[:62] + "..."
    if len(description) > 165:
        description = description[:162] + "..."

    return title, description


def categorize_url(url):
    """Categorize URL by its path pattern."""
    path = urlparse(url).path
    if "/authors/" in path:
        return "author"
    elif "/image-gallery/plants/pages/" in path:
        return "image_plant"
    elif "/image-gallery/polarizedlight/pages/" in path:
        return "image_polarized"
    elif "/image-gallery/abramowitz/pages/" in path:
        return "image_abramowitz"
    elif "/image-gallery/ratbrain/pages/" in path:
        return "image_ratbrain"
    elif "/image-gallery/polarizedlight/" in path:
        return "image_polarized_index"
    elif "/image-gallery/" in path:
        return "image_gallery"
    elif "/video-gallery/" in path:
        return "video_gallery"
    elif "/tutorials/" in path:
        return "tutorial"
    elif "/knowledge-hub/techniques/fluorescence/gallery/" in path:
        return "image_fluorescence"
    elif "/knowledge-hub/techniques/dic/dicgallery/" in path:
        return "image_dic"
    elif "/knowledge-hub/techniques/darkfieldgallery/" in path:
        return "image_darkfield"
    elif "/knowledge-hub/techniques/phasegallery/" in path:
        return "image_phase"
    elif "/knowledge-hub/anatomy/brightfieldgallery/" in path:
        return "image_brightfield"
    elif "/knowledge-hub/digital-imaging/concepts/" in path:
        return "digital_concept"
    elif "/knowledge-hub/digital-imaging/" in path:
        return "digital_imaging"
    elif "/knowledge-hub/techniques/" in path:
        return "technique"
    elif "/knowledge-hub/anatomy/" in path:
        return "anatomy"
    elif "/knowledge-hub/lightandcolor/" in path:
        return "light_color"
    elif "/knowledge-hub/photomicrography" in path:
        return "photomicrography"
    elif "/knowledge-hub/resources/" in path:
        return "resource_links"
    elif "/knowledge-hub/virtual/" in path:
        return "virtual_microscope"
    elif "/knowledge-hub" in path:
        return "knowledge_hub"
    elif "/legal/" in path or path.endswith("/legal"):
        return "legal"
    elif "/support/" in path or path.endswith("/support"):
        return "support"
    elif "/landing/" in path:
        return "landing"
    elif "/webinars" in path:
        return "webinars"
    elif "/news" in path:
        return "news"
    elif "/locations" in path:
        return "locations"
    elif "/downloads/" in path:
        return "downloads"
    elif "/oem-components/" in path:
        return "oem"
    elif "/light/" in path:
        return "product"
    elif "/learn" in path:
        return "learn"
    elif "/insights" in path:
        return "insights"
    elif "/microscope-resource" in path:
        return "resource_center"
    else:
        return "other"


def main():
    # Load crawl data
    with open("/home/user/title-tag-optimizer/crawl_data.json") as f:
        crawl_data = json.load(f)

    print(f"Processing {len(crawl_data)} pages...\n")

    rows = []
    for data in crawl_data:
        url = data["url"]
        category = categorize_url(url)
        current_title = data["current_title"]
        current_desc = data["current_meta_description"]

        optimized_title, optimized_desc = generate_title_and_description(data)

        rows.append({
            "URL": url,
            "Category": category,
            "Current Title": current_title,
            "Current Title Length": len(current_title),
            "Optimized Title": optimized_title,
            "Optimized Title Length": len(optimized_title),
            "Current Meta Description": current_desc,
            "Current Meta Desc Length": len(current_desc),
            "Optimized Meta Description": optimized_desc,
            "Optimized Meta Desc Length": len(optimized_desc),
            "H1": data["h1"],
            "Content Preview": data["content_preview"][:200],
        })

    df = pd.DataFrame(rows)

    # Save to CSV
    csv_path = "/home/user/title-tag-optimizer/optimized_title_tags.csv"
    df.to_csv(csv_path, index=False)
    print(f"Saved to {csv_path}")

    # Save to Excel
    xlsx_path = "/home/user/title-tag-optimizer/optimized_title_tags.xlsx"
    df.to_excel(xlsx_path, index=False, engine="openpyxl")
    print(f"Saved to {xlsx_path}")

    # Print summary statistics
    print(f"\n{'='*70}")
    print(f"OPTIMIZATION SUMMARY")
    print(f"{'='*70}")
    print(f"Total pages processed: {len(df)}")
    print(f"\nCurrent title lengths:")
    print(f"  Average: {df['Current Title Length'].mean():.0f} characters")
    print(f"  Min: {df['Current Title Length'].min()} characters")
    print(f"  Max: {df['Current Title Length'].max()} characters")
    print(f"\nOptimized title lengths:")
    print(f"  Average: {df['Optimized Title Length'].mean():.0f} characters")
    print(f"  Min: {df['Optimized Title Length'].min()} characters")
    print(f"  Max: {df['Optimized Title Length'].max()} characters")
    print(f"\nOptimized description lengths:")
    print(f"  Average: {df['Optimized Meta Desc Length'].mean():.0f} characters")
    print(f"  Min: {df['Optimized Meta Desc Length'].min()} characters")
    print(f"  Max: {df['Optimized Meta Desc Length'].max()} characters")
    print(f"\nPages by category:")
    for cat, count in df["Category"].value_counts().items():
        print(f"  {cat}: {count}")

    # Show sample of results
    print(f"\n{'='*70}")
    print(f"SAMPLE RESULTS (first 15)")
    print(f"{'='*70}")
    for _, row in df.head(15).iterrows():
        print(f"\nURL: {row['URL']}")
        print(f"  Current:   \"{row['Current Title']}\" ({row['Current Title Length']}ch)")
        print(f"  Optimized: \"{row['Optimized Title']}\" ({row['Optimized Title Length']}ch)")
        print(f"  Meta Desc: \"{row['Optimized Meta Description'][:100]}...\"")


if __name__ == "__main__":
    main()
