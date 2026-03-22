CREATE TABLE IF NOT EXISTS decanatlogin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS etudiant (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Sexe TEXT,
    ProvinceOrigine TEXT,
    Nom TEXT,
    Postnom TEXT,
    Prenom TEXT
);

CREATE TABLE IF NOT EXISTS inscription (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_etudiant INTEGER,
    CodPro TEXT,
    decision TEXT,
    frais_payes REAL DEFAULT 0,
    frais_total REAL DEFAULT 0,
    moyenne_annuelle REAL,
    FOREIGN KEY (id_etudiant) REFERENCES etudiant(id)
);

-- Sample Data
INSERT INTO decanatlogin (username, password, role) VALUES ('admin', 'admin123', 'admin');

INSERT INTO etudiant (Sexe, ProvinceOrigine, Nom, Postnom, Prenom) VALUES 
('M', 'NORD-KIVU', 'Kambale', 'Vosi', 'Jean'),
('F', 'NORD-KIVU', 'Kavira', 'Mutete', 'Marie'),
('M', 'ITURI', 'Mumbere', 'Siku', 'Paul'),
('F', 'SUD-KIVU', 'Mamy', 'Nabintu', 'Alice'),
('M', 'KINSHASA', 'Lola', 'Papy', 'Georges'),
('M', 'NORD KIVU', 'Kasereka', 'Lwanzo', 'Pierre'),
('F', 'NORK-KIVU', 'Masika', 'Mali', 'Angel'),
('M', 'GOMA', 'Muhindo', 'Nzanzu', 'David');

INSERT INTO inscription (id_etudiant, CodPro, decision, frais_payes, frais_total, moyenne_annuelle) VALUES 
(1, 'L1_INFO', 'GD', 450, 500, 16),
(2, 'L1_INFO', 'D', 300, 500, 13),
(3, 'L1_ECON', 'GD', 500, 500, 15.5),
(4, 'L2_INFO', 'D', 200, 500, 12),
(5, 'L1_ECON', 'AF', 400, 500, 9),
(6, 'L1_INFO', 'D', 150, 500, 11),
(7, 'L1_ECON', 'D', 100, 500, 10),
(8, 'L2_INFO', 'GD', 500, 500, 17);
