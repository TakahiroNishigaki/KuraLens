CREATE TABLE IF NOT EXISTS project (
    id INTEGER PRIMARY KEY,
    project_name TEXT NOT NULL UNIQUE,
    project_dir TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS asset (
    id INTEGER PRIMARY KEY,
    asset_name TEXT NOT NULL,
    project_id INTEGER NOT NULL REFERENCES project(id),
    thumbnail_path TEXT,
    UNIQUE (asset_name, project_id)
);

/*
INTEGER PRIMARY KEY: idの番号を自動でつけてくれる
NOT NULL: 空欄を許さない
REFERENCES: 外部キー 別の表のidを指す
UNIQUE(A, B): AとBの組み合わせの重複を許さない
*/