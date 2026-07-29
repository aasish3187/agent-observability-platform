from setuptools import setup, find_packages

setup(
    name="agent-genome",
    version="0.1.0",
    description="Agent Genome Python SDK for observability and governance",
    author="Agent Genome",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.27.0",
    ],
    python_requires=">=3.8",
)
