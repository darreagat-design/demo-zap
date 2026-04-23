CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(64) NOT NULL,
    full_name VARCHAR(120) NOT NULL
);

CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Usuario demo:
-- username: demo
-- password: demo123
-- Hash SHA-256 simple usado solo para laboratorio local.
INSERT INTO users (username, password_hash, full_name)
VALUES (
    'demo',
    'd3ad9315b7be5dd53b31a273b3b3aba5defe700808305aa16a3062b76658a791',
    'Usuario Demo'
)
ON CONFLICT (username) DO NOTHING;

INSERT INTO comments (user_id, content)
SELECT id, 'Primer comentario de ejemplo para la demo DevSecOps.'
FROM users
WHERE username = 'demo'
AND NOT EXISTS (SELECT 1 FROM comments);
