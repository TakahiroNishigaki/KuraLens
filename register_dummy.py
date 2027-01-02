"""ダミー画像をDBに登録する"""
from database import connect, create_table
from settings import IMAGE_ROOT, PROJECT_NAME_LIST

def register_project(connection, project_name, project_dir):
    cursor = connection.execute(
        "INSERT INTO project (project_name, project_dir) VALUES (?, ?)",
        (project_name, str(project_dir)),
    )
    project_id = cursor.lastrowid

    for path in sorted(project_dir.glob("*.png")):
        asset_name = path.stem
        thumbnail_path = path.relative_to(project_dir)
        connection.execute(
            "INSERT INTO asset (asset_name, project_id, thumbnail_path) VALUES (?, ?, ?)",
            (asset_name, project_id, thumbnail_path.as_posix()),
        )


def main():
    create_table()
    connection = connect()
    with connection:
        for name in PROJECT_NAME_LIST:
            project_name = f"project_{name}"
            project_dir = IMAGE_ROOT.resolve() / project_name
            register_project(connection, project_name, project_dir)
    connection.close()


if __name__ == "__main__":
    main()