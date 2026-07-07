// server.js (Node.js com Express + SQLite)
const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json());

// Conectar ao SQLite
const db = new sqlite3.Database('parking.db');

// Criar tabelas
db.run(`
    CREATE TABLE IF NOT EXISTS vagas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero TEXT,
        tipo TEXT,
        status TEXT,
        placa TEXT
    )
`);

// Rotas API
app.get('/api/vagas', (req, res) => {
    db.all('SELECT * FROM vagas', (err, rows) => {
        res.json(rows);
    });
});

app.post('/api/vagas', (req, res) => {
    const { numero, tipo, status, placa } = req.body;
    db.run(
        'INSERT INTO vagas (numero, tipo, status, placa) VALUES (?, ?, ?, ?)',
        [numero, tipo, status, placa],
        function(err) {
            res.json({ id: this.lastID });
        }
    );
});

app.listen(3000, () => console.log('API rodando na porta 3000'));