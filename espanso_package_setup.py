import os
import shutil

ESPANSO_YML_FILENAME = "arcraiders_quests_espanso.yml"
ESPANSO_PACKAGE_NAME = "arc-raiders"

def get_espanso_packages_path():
    home_dir = os.path.expanduser("~")
    return os.path.join(home_dir, "AppData", "Roaming", "espanso", "match", "packages")

def install_package_file(src_file, package_name):
    espanso_path = get_espanso_packages_path()
    package_dir = os.path.join(espanso_path, package_name)
    if not os.path.exists(package_dir):
        os.makedirs(package_dir)
        print(f"Created package directory: {package_dir}")

    dest_path = os.path.join(package_dir, os.path.basename(src_file))

    try:
        shutil.copy(src_file, dest_path)
        print(f"Copied {src_file} to {dest_path}")
        print(f"Espanso package '{package_name}' installed successfully.")
    except Exception as e:
        print(f"Failed to copy file: {e}")

if __name__ == "__main__":
    if not os.path.isfile(ESPANSO_YML_FILENAME):
        print(f"YAML file '{ESPANSO_YML_FILENAME}' not found in current directory.")
    else:
        install_package_file(ESPANSO_YML_FILENAME, ESPANSO_PACKAGE_NAME)
