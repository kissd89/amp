import os
import subprocess


class DbtRunner:
    def __init__(
        self,
        *,
        project_dir: str,
        profiles_dir: str,
        dbt_executable: str | None = None,
    ) -> None:
        """Initialize dbt runner settings."""
        self.project_dir = project_dir
        self.profiles_dir = profiles_dir
        self.dbt_executable = dbt_executable or os.environ.get("DBT_EXECUTABLE", "/opt/dbt-venv/bin/dbt")

    def run(self) -> None:
        """Run dbt models using the configured project and profiles directories."""
        subprocess.run(
            [
                self.dbt_executable,
                "run",
                "--project-dir",
                self.project_dir,
                "--profiles-dir",
                self.profiles_dir,
            ],
            check=True,
        )
