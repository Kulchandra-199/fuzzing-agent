"""Setup script for cursor-fuzzing-agent."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cursor-fuzzing-agent",
    version="0.1.0",
    author="Kulchandra",
    description="AI-powered API fuzzing agent using Gemini",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "httpx>=0.25.0",
        "typer>=0.9.0",
        "pydantic>=2.0.0",
        "prance>=23.6.0.0",
        "google-generativeai>=0.3.0",
        "rich>=13.0.0",
        "asyncio-throttle>=1.0.0",
        "click>=8.0.0",
        "pyyaml>=6.0",
        "jsonschema>=4.0.0",
    ],
    entry_points={
        "console_scripts": [
            "cursor=cursor.cli:app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)

