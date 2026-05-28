CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    age INT,
    gender VARCHAR(10),
    conditions TEXT,
    genetics TEXT
);

CREATE TABLE IF NOT EXISTS drugs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    category VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS interactions (
    id SERIAL PRIMARY KEY,
    drug1_id INT,
    drug2_id INT,
    severity VARCHAR(50),
    description TEXT
);