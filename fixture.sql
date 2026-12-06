PRAGMA foreign_keys = ON;
CREATE TABLE stations (
    name TEXT PRIMARY KEY,
    recipe TEXT NOT NULL,
    backup_ok INTEGER NOT NULL CHECK (backup_ok IN (0, 1))
);
CREATE TABLE passes (
    id INTEGER PRIMARY KEY,
    serial TEXT NOT NULL,
    attempt INTEGER NOT NULL,
    side TEXT NOT NULL CHECK (side IN ('TOP', 'BOTTOM')),
    station TEXT NOT NULL REFERENCES stations(name),
    UNIQUE (serial, attempt, side)
);
CREATE TABLE findings (
    pass_id INTEGER NOT NULL REFERENCES passes(id),
    component TEXT NOT NULL,
    verdict TEXT NOT NULL CHECK (verdict IN ('false_call', 'defect', 'pass')),
    evidence TEXT NOT NULL UNIQUE,
    PRIMARY KEY (pass_id, component)
);
CREATE TABLE ticket_events (
    ticket INTEGER NOT NULL,
    step INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'assigned', 'closed')),
    message TEXT NOT NULL,
    PRIMARY KEY (ticket, step)
);
INSERT INTO stations VALUES ('BENCH-A', 'DEMO-3', 1), ('BENCH-B', 'DEMO-2', 0);
INSERT INTO passes VALUES (1,'DEMO-BOARD-01',1,'TOP','BENCH-A'),
    (2,'DEMO-BOARD-01',2,'TOP','BENCH-A'),(3,'DEMO-BOARD-01',1,'BOTTOM','BENCH-B'),
    (4,'DEMO-BOARD-02',1,'TOP','BENCH-A');
INSERT INTO findings VALUES (1,'R7','false_call','sample-a'),(2,'R7','defect','sample-b'),
    (3,'R7','pass','sample-c'), (1,'C3','pass','sample-d'), (4,'R7','pass','sample-e');
INSERT INTO ticket_events VALUES (1001,1,'open','Example station reported a stale recipe'),
    (1001,2,'assigned','Assigned to the demo support queue'),(1002,1,'open','Example backup failed'),
    (1002,2,'closed','Backup confirmed on the demo station');
