FROM node:18-alpine

WORKDIR /app

# install dependencies
COPY package.json package-lock.json* ./
RUN npm install

# copy source code
COPY . .

# expose dev server port
EXPOSE 5175

# start vite dev server by default
CMD ["npm", "run", "dev"]
