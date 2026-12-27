from psycopg import Connection

# Import existing portfolio repository functions.
from features.profile.repository import get_profile_data
from features.education.repository import get_all_education
from features.projects.repository import get_all_projects
from features.skills.repository import get_all_skills
from features.project_skills.repository import get_project_skills
from features.posts.repository import get_all_published_posts


# Retrieve portfolio information and prepare AI context.
def retrieve_portfolio_context(connection: Connection):

    context_parts = []
    sources = []

    # 1. Retrieve profile information.
    profile = get_profile_data(connection)

    if profile:
        context_parts.append(
            f"PROFILE:\n{dict(profile)}"
        )

        sources.append({
            "title": "Rajveer's Profile",
            "type": "profile"
        })

    # 2. Retrieve education information.
    education_records = get_all_education(connection)

    if education_records:
        context_parts.append(
            f"EDUCATION:\n{[dict(record) for record in education_records]}"
        )

        sources.append({
            "title": "Education",
            "type": "education"
        })

    # 3. Retrieve published projects.
    projects = get_all_projects(connection)

    for project in projects:

        project_data = dict(project)

        # Retrieve the skills used in this project.
        project_skills = get_project_skills(
            connection,
            project_data["slug"]
        )

        project_data["skills"] = [
            dict(skill) for skill in project_skills
        ]

        context_parts.append(
            f"PROJECT:\n{project_data}"
        )

        sources.append({
            "title": project_data["title"],
            "type": "project",
            "slug": project_data["slug"]
        })

    # 4. Retrieve skills.
    skills = get_all_skills(connection)

    if skills:
        context_parts.append(
            f"SKILLS:\n{[dict(skill) for skill in skills]}"
        )

        sources.append({
            "title": "Technical Skills",
            "type": "skill"
        })

    # 5. Retrieve published blog posts.
    posts = get_all_published_posts(connection)

    if posts:
        context_parts.append(
            f"PUBLISHED POSTS:\n{[dict(post) for post in posts]}"
        )

        sources.append({
            "title": "Published Posts",
            "type": "post"
        })

    # Combine all retrieved information into one context.
    context = "\n\n".join(context_parts)

    return {
        "context": context,
        "sources": sources
    }