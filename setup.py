from setuptools import find_packages, setup

VERSION = "0.1.0"
DESCRIPTION = "General Python utils for End-to-End 3D AI Automation"

setup(
    name="si_python_utils",
    version=VERSION,
    author="Yunus Skeete",
    author_email="yunus@spatial-intelligence.co.uk",
    description=DESCRIPTION,
    url="https://github.com/3D-Intelligence/eng-3d-python-utils.git",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.115.12",
        "pydantic==2.11.5",
        "requests==2.32.3",
        "uvicorn==0.34.2",
        "python-dotenv==1.1.0",
    ],
    extras_require={
        "arrays": ["numpy==2.2.6"],
        "azure": ["azure-keyvault==4.2.0", "azure-identity==1.19.0"],
        "images": ["pillow==11.2.1"],
        "lavis": ["salesforce-lavis==1.0.2"],
        "library": ["pymongo==4.13.0"],
        "llms": ["openai==1.83.0"],
        "plots": ["plotly==6.1.2"],
        "storage": ["boto3==1.38.35", "botocore==1.38.35", "mypy-boto3-s3==1.38.26"],
        "transformers": ["sentence-transformers==3.0.1"],
        "vectors": ["weaviate-client==4.15.0"],
    },
    keywords=[
        "python",
        "pydantic",
        "mongodb",
        "weaviate",
        "boto3",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: POSIX :: Linux",
    ],
    python_requires=">=3.10",
)
