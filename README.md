# Blog API

## ERD

<img src="./docs/screenshots/ERD.png" alt="Entity Relationship Diagram">

## Seeding

### Command information
<img src="./docs/screenshots/seed_help.png" alt="Seed command help">

### Command execute example
<img src="./docs/screenshots/seed_example.png" alt="Seed execute command example">

## Admin

### Dashboard
<img src="./docs/screenshots/admin_dashboard.png" alt="Admin dashboard preview">

### Post filters
<img src="./docs/screenshots/post_list_filters.png" alt="Admin post filters preview">

### Post edit 
<img src="./docs/screenshots/post_edit_page.png" alt="Admin post edit preview">

### Users list
<img src="./docs/screenshots/users_list.png" alt="Admin users preview">

## Queries
<img src="./docs/screenshots/queries_help.png" alt="Queries command help">

<img src="./docs/screenshots/query_26.png" alt="Query 26">
<img src="./docs/screenshots/query_41.png" alt="Query 41">

## API

### Part 1 — Users and JWT

| Method  | URL                              | Who       | What it does                                                        |
|---------|----------------------------------|-----------|---------------------------------------------------------------------|
| `POST`  | `/api/auths/v1/users/register`   | everyone  | Creates a user. Answer: `id`, `email`, `first_name`, `last_name`    |
| `POST`  | `/api/auths/v1/users/login`      | everyone  | Email + password → the user's data in the body, the tokens in the headers |
| `POST`  | `/api/auths/v1/token/refresh`    | everyone  | The refresh token in the body → a new access token in the header    |
| `GET`   | `/api/auths/v1/users/me`         | logged in | Your profile                                                        |
| `PATCH` | `/api/auths/v1/users/me`         | logged in | Changes your `first_name` and `last_name`                           |

### Part 2 — Blog Endpoints

| Method   | URL                                    | Who                  | What it does                                                    |
|----------|----------------------------------------|----------------------|-----------------------------------------------------------------|
| `GET`    | `/api/blog/v1/categories`              | everyone             | All categories, A → Z                                           |
| `GET`    | `/api/blog/v1/tags`                    | everyone             | All tags, A → Z                                                 |
| `GET`    | `/api/blog/v1/posts`                   | everyone             | Published posts, newest first, 10 per page. `?category=<slug>`: only this category |
| `POST`   | `/api/blog/v1/posts`                   | logged in            | Creates a post. The author is the current user                  |
| `GET`    | `/api/blog/v1/posts/<id>`              | everyone             | One post. A draft: only for its author                          |
| `PATCH`  | `/api/blog/v1/posts/<id>`              | the author           | Changes the post                                                |
| `DELETE` | `/api/blog/v1/posts/<id>`              | the author or staff  | Deletes the post                                                |
| `GET`    | `/api/blog/v1/posts/<id>/comments`     | everyone             | Comments of a published post, oldest first                      |
| `POST`   | `/api/blog/v1/posts/<id>/comments`     | logged in            | Adds a comment to a published post                              |


## Redis and Celery

### Redis
```bash
docker run -d --name blog-redis -p 6379:6379 redis:7
```

### Celery
```bash
celery -A settings worker --loglevel=info    # in a second terminal
```