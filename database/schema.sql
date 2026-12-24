CREATE TABLE IF NOT EXISTS libros (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    libro  TEXT NOT NULL,
    autor  TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'No leido'
           CHECK (estado IN ('No leido', 'Leido', 'Empezado', 'Abandonado')),
    genero TEXT
);
