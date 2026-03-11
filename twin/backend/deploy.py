"""
Lambda deployment packager — builds a zip containing the backend code
and all pip dependencies, using Docker for Lambda runtime compatibility.
"""

import os
import shutil
import zipfile
import subprocess


def main():
    print("Creating Lambda deployment package...")

    # Clean up previous builds
    if os.path.exists("lambda-package"):
        shutil.rmtree("lambda-package")
    if os.path.exists("lambda-deployment.zip"):
        os.remove("lambda-deployment.zip")

    os.makedirs("lambda-package")

    # Install dependencies via Docker (matches Lambda runtime exactly)
    print("Installing dependencies for Lambda runtime...")
    subprocess.run(
        [
            "docker", "run", "--rm",
            "-v", f"{os.getcwd()}:/var/task",
            "--platform", "linux/amd64",
            "--entrypoint", "",
            "public.ecr.aws/lambda/python:3.12",
            "/bin/sh", "-c",
            (
                "pip install --target /var/task/lambda-package "
                "-r /var/task/requirements.txt "
                "--platform manylinux2014_x86_64 --only-binary=:all: --upgrade"
            ),
        ],
        check=True,
    )

    # Copy application source files
    print("Copying application files...")
    for fname in ["server.py", "lambda_handler.py", "context.py", "resources.py"]:
        if os.path.exists(fname):
            shutil.copy2(fname, "lambda-package/")

    # Copy data directory
    if os.path.exists("data"):
        shutil.copytree("data", "lambda-package/data")

    # Create the deployment zip
    print("Creating zip file...")
    with zipfile.ZipFile("lambda-deployment.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk("lambda-package"):
            for f in files:
                full = os.path.join(root, f)
                arcname = os.path.relpath(full, "lambda-package")
                z.write(full, arcname)

    size_mb = os.path.getsize("lambda-deployment.zip") / (1024 * 1024)
    print(f"✓ Created lambda-deployment.zip ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
