# Build docker image
docker build -t myimage -f Dockerfile ..

# Run docker image
docker run -d --name mycontainer -p 8000:80 myimage

# Run docker compose
docker compose up -d --build