from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path


DEFAULT_COMPILER = Path(r"C:\msys64\ucrt64\bin\g++.exe")


def find_compiler(configured: str = "") -> str:
    candidates = [configured, str(DEFAULT_COMPILER), shutil.which("g++") or ""]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate))
    return ""


def _clean(text: str) -> str:
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text).strip()


@dataclass
class CompileResult:
    ok: bool
    output: str
    error: str = ""
    elapsed_ms: int = 0
    timed_out: bool = False


class CompilerService:
    """Compile a temporary C++17 translation unit and optionally run it."""

    def compile(self, source: str, compiler_path: str = "", *, run: bool = False,
                stdin: str = "", timeout: int = 10) -> CompileResult:
        compiler = find_compiler(compiler_path)
        if not compiler:
            return CompileResult(False, "", "G++ topilmadi. Settings sahifasida g++.exe manzilini tanlang.")
        started = time.perf_counter()
        try:
            with tempfile.TemporaryDirectory(prefix="cpp_learning_") as temp:
                folder = Path(temp)
                cpp = folder / "main.cpp"
                binary = folder / ("program.exe" if os.name == "nt" else "program")
                cpp.write_text(source, encoding="utf-8")
                command = [compiler, "-std=c++17", "-Wall", "-Wextra", "-O0", str(cpp), "-o", str(binary)]
                built = subprocess.run(command, cwd=folder, capture_output=True, text=True,
                                       encoding="utf-8", errors="replace", timeout=timeout,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                elapsed = int((time.perf_counter() - started) * 1000)
                if built.returncode:
                    return CompileResult(False, "", _clean(built.stderr or built.stdout), elapsed)
                warnings = _clean(built.stderr)
                if not run:
                    message = "Kompilyatsiya muvaffaqiyatli."
                    if warnings:
                        message += "\n\nOgohlantirishlar:\n" + warnings
                    return CompileResult(True, message, elapsed_ms=elapsed)
                try:
                    for attempt in range(5):
                        try:
                            executed = subprocess.run([str(binary)], cwd=folder, input=stdin, capture_output=True,
                                                      text=True, encoding="utf-8", errors="replace", timeout=timeout,
                                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                            break
                        except PermissionError:
                            if attempt == 4:
                                raise
                            time.sleep(0.15 * (attempt + 1))
                except subprocess.TimeoutExpired:
                    elapsed = int((time.perf_counter() - started) * 1000)
                    return CompileResult(False, "", f"Dastur {timeout} soniya ichida tugamadi. Ehtimol sikl to'xtamayapti.", elapsed, True)
                elapsed = int((time.perf_counter() - started) * 1000)
                output = _clean(executed.stdout)
                if executed.stderr:
                    output = (output + "\n" + _clean(executed.stderr)).strip()
                if executed.returncode:
                    return CompileResult(False, output, f"Dastur {executed.returncode} kodi bilan tugadi.", elapsed)
                if warnings:
                    output = (output + "\n\nCompiler ogohlantirishlari:\n" + warnings).strip()
                return CompileResult(True, output or "(dastur chiqish bermadi)", elapsed_ms=elapsed)
        except subprocess.TimeoutExpired:
            elapsed = int((time.perf_counter() - started) * 1000)
            return CompileResult(False, "", f"Kompilyatsiya {timeout} soniyada tugamadi.", elapsed, True)
        except (OSError, UnicodeError) as exc:
            return CompileResult(False, "", f"Kompilyator xatosi: {exc}", int((time.perf_counter() - started) * 1000))

