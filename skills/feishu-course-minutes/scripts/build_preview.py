"""Build the optional segmented transport using an isolated copy of the official CLI."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

MODULE = "github.com/larksuite/cli@v1.0.97"
SUM = "h1:cOGVT4wH+WXZbS/PEHH/KLrsfBBu2SoTbjXJCtxz6us="
PATCH = """
if fmt.Sprint(query["preview_type"])!="4" || len(queryParams["version"])==0 ||
  fileToken=="" || fileToken!=os.Getenv("COURSE_PREVIEW_TOKEN") {
    return nil,fmt.Errorf("expected a selected, versioned 360p preview")
}
source:=download.ImmutableSource(func(c context.Context,q download.Request)(*http.Response,error){
    req:=*apiReq
    return runtime.DoAPIStream(c,&req,client.WithHeaders(q.Headers()))
})
resp,err:=download.Open(ctx,source,download.Options{})
"""


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    dest = parser.parse_args().output.absolute()
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        src = Path(tmp) / "cli"
        meta = json.loads(
            subprocess.check_output(["go", "mod", "download", "-json", MODULE], cwd=tmp)
        )
        if meta["Sum"] != SUM:
            raise ValueError("Unexpected module checksum")
        shutil.copytree(meta["Dir"], src)
        try:
            for base, _, _ in os.walk(src):
                Path(base).chmod(0o700)
            p = src / "shortcuts/drive/drive_preview_common.go"
            p.chmod(0o600)
            s = p.read_text(encoding="utf-8")
            old = "resp, err := runtime.DoAPIStream(ctx, apiReq)"
            if s.count(old) != 1:
                raise ValueError("Unexpected source layout")
            s = s.replace(
                '"net/http"',
                '''"net/http"
    "os"
    "github.com/larksuite/cli/internal/client"
    "github.com/larksuite/cli/extension/download"''',
            )
            p.write_text(s.replace(old, PATCH), encoding="utf-8")
            subprocess.run(
                ["go", "build", "-mod=readonly", "-o", str(dest), "."],
                cwd=src,
                check=True,
            )
        finally:
            for base, _, _ in os.walk(src):
                Path(base).chmod(0o700)
    print(dest)


if __name__ == "__main__":
    main()
