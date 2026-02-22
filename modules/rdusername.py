import json
import os
import re
import sys
from typing import Any, Dict


def loadConfig(configPath: str) -> Dict[str, Any]:
    try:
        with open(configPath, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Không tìm thấy file config: {configPath}")
    except json.JSONDecodeError as e:
        raise ValueError(f"File config không hợp lệ: {e}")
    except UnicodeDecodeError:
        raise ValueError(f"Lỗi encoding file config. Vui lòng kiểm tra file có đúng định dạng UTF-8!")

def saveConfig(configPath: str, data: Dict[str, Any]) -> None:
    try:
        with open(configPath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        raise RuntimeError(f"Không thể ghi file config: {e}")
def createUsername(baseUserName: str) -> str:
    match = re.match(r"^(.*?)(\d+)$", baseUserName)
    if match:
        base = match.group(1)
        current_num = int(match.group(2))
        if current_num < 1010:
            next_num = 1010
        else:
            next_num = current_num + 1
            if next_num > 9999999999:
                next_num = 1010
    else:
        base = baseUserName
        next_num = 1010
    return f"{base}{next_num}"
def main() -> None:
    if getattr(sys, 'frozen', False):
        root_dir = os.path.dirname(sys.executable)
    else:
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    configPath = os.path.join(root_dir, "config.json")
    if not os.path.exists(configPath):
        raise FileNotFoundError(f"Không tìm thấy file: {configPath}")
    config = loadConfig(configPath)
    UsErNaMe = config.get("userName", "hoanggiakiet")
    newUserName = createUsername(UsErNaMe)
    config["userName"] = newUserName
    saveConfig(configPath, config)
    print(newUserName)
if __name__ == "__main__":
    main()


