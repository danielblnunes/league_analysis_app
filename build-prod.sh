#!/bin/bash

# Set variables
IMAGE_NAME="uaeproleague/league_analysis_app"
VERSION="0.0.01"
TAG="prod"
LATEST_TAG="latest"
DOCKERFILE="Dockerfile"

if [ ! -f "requirements.txt" ]; then
    echo "ERROR: requirements.txt not found!"
    exit 1
fi

# Build the Docker image with multiple tags
docker build -t ${IMAGE_NAME}:${VERSION}-${TAG} -t ${IMAGE_NAME}:${LATEST_TAG} .

# Push the Docker image to Docker Hub
docker push ${IMAGE_NAME}:${VERSION}-${TAG}
docker push ${IMAGE_NAME}:${LATEST_TAG}

echo "Docker images for dev environment have been built and pushed successfully."