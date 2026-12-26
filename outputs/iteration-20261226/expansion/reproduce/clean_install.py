"""Install the source-only package in a disposable Windows venv and test it without any project credentials."""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from hashlib import sha256
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import socket

BASE=Path(__file__).resolve().parent
ARCHIVE=BASE/'OCS_Flash_QA_Source.zip'
WORK=BASE.parents[3]/'project/qa_system/runtime/iteration-20261226'


def run(wheels=None):
    from playwright.sync_api import sync_playwright,expect
    assert sys.version_info[:2]==(3,12) and sys.platform=='win32'
    WORK.mkdir(exist_ok=True,parents=True)
    env={k:v for k,v in os.environ.items() if not any(w in k.upper() for w in [
        "PYTHON", "VIRTUAL_ENV", "API_KEY", "DEEPSEEK", "EMBEDDING", "OCS_", "STREAMLIT_",
        "OPENAI", "GITHUB_", "PRIVATE_KEY", "AUTH_TOKEN", "DATABASE_URL", "HF_TOKEN"
    ])}
    env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PIP_DISABLE_PIP_VERSION_CHECK="1")
    result={"archive":sha256(ARCHIVE.read_bytes()).hexdigest(),"python":sys.version.split()[0],
            "fresh_venv":True,"same_computer":True,"dependencies":"local wheels" if wheels else "pip with pinned Windows requirements",
            "provider_calls":0}
    assert result["archive"]==json.loads((BASE/"software.json").read_text("utf-8"))["software_sha256"]
    with TemporaryDirectory(prefix="ocs-") as folder:
        top=Path(folder)
        with ZipFile(ARCHIVE) as z:
            assert not z.testzip()
            for name in z.namelist():
                path=PurePosixPath(name)
                assert not path.is_absolute() and '..' not in path.parts and 'runtime' not in path.parts
                assert path.name!='.env' and ':' not in name and '\\' not in name
            z.extractall(top)
        root=top/'project/qa_system'
        py=root/'.venv-win/Scripts/python.exe'
        def command(stage,*args,python=py):
            print(stage,flush=True)
            p=subprocess.run([str(python),"-I","-B","-X","utf8",*args],cwd=root,env=env,
                             capture_output=True,timeout=3600,creationflags=subprocess.CREATE_NO_WINDOW)
            if p.returncode:
                log=WORK/f"flash-clean-{stage}.txt"
                log.write_bytes(p.stdout+b"\n"+p.stderr)
                raise RuntimeError(f"{stage} failed. Local diagnostic in {log.name}")
            return p.stdout.decode('utf8').strip()
        command("venv","-m","venv",".venv-win",python=sys.executable)
        assert "include-system-site-packages = false" in (root/'.venv-win/pyvenv.cfg').read_text('utf8').lower()
        if wheels:
            manifest=json.loads((wheels.parent/'windows-wheels.json').read_text('utf8'))
            expected=manifest["files"]
            assert manifest["lock_sha256"]==sha256((root/'requirements-lock-windows.txt').read_bytes()).hexdigest()
            assert all(f.is_file() and not f.is_symlink() and f.suffix=='.whl' for f in wheels.iterdir())
            assert {f.name:sha256(f.read_bytes()).hexdigest() for f in wheels.iterdir()}==expected
            result.update(verified_wheels=len(expected),pip_no_index=True)
        local=[] if not wheels else ['--no-index','--find-links',str(wheels.resolve())]
        command("install","-m","pip","--isolated","--disable-pip-version-check","install","--no-input",
                "--retries","1","--timeout","25",*local,"-r","requirements-lock-windows.txt")
        command("dependency-check","-m","pip","--isolated","--disable-pip-version-check","check")
        result["pip_check"]=True
        def normalize(name):
            return re.sub("[-_.]+","-",name).lower()
        installed={normalize(dep['name']):dep['version'] for dep in json.loads(
            command("installed-versions","-m","pip","--isolated","--disable-pip-version-check","list","--format=json"))}
        pins=[line.split("==") for line in (root/'requirements-lock-windows.txt').read_text("utf8").splitlines()
              if "==" in line]
        assert all(installed[normalize(dep)]==version for dep,version in pins)
        result.update(pins=len(pins),installed_pins_verified=True,application_version=installed["ocs-qa"])
        command("verify-location","-c","import ocs_qa, pathlib;assert pathlib.Path(ocs_qa.__file__).resolve().parent==pathlib.Path.cwd()/'ocs_qa'")
        status=json.loads(command("empty-store","-m","ocs_qa","status"))
        assert status['documents']==0 and not (root/'.env').exists()
        result["empty_store"]=True
        sample=json.loads(command("offline-example","tools/offline_example.py"))
        assert sample["synthetic"] and sample["provider_calls"]==0
        assert [x.get("colour") for x in sample["results"]]==["蓝色","绿色",None]
        assert sample["results"][-1]["status"]=="missing_edition"
        result["synthetic_example"]=True
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}"
        print("fresh browser",flush=True)
        with (WORK/'flash-clean-ui.txt').open('wb') as log:
            server=subprocess.Popen([str(py),'-I','-B','-X','utf8','-m','streamlit','run','app.py',
                                     '--server.address=127.0.0.1',f'--server.port={port}',
                                     '--server.headless=true','--browser.gatherUsageStats=false'],
                                     cwd=root,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                for _ in range(90):
                    if server.poll() is not None:
                        raise RuntimeError("Streamlit stopped during startup")
                    try:
                        with urllib.request.urlopen(url+'/_stcore/health',timeout=1) as response:
                            if response.read().strip()==b'ok':
                                break
                    except OSError:
                        time.sleep(.35)
                else:
                    raise RuntimeError("No local service")
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
                    page=browser.new_page(viewport={"width":1480,"height":940})
                    page.route("**/*",lambda route: route.continue_() if route.request.url.startswith(url+'/') else route.abort())
                    page.goto(url)
                    expect(page.get_by_role("tab",name="资料管理")).to_be_visible(timeout=30000)
                    expect(page.get_by_role("combobox",name="问答模型")).to_have_value("deepseek-flash")
                    page.get_by_role("tab",name="Flash 同题对照").click()
                    page.get_by_role("button",name="查看两份回答").click()
                    expect(page.get_by_text("归档文件缺失",exact=False)).to_be_visible(timeout=15000)
                    result.update(flash_default=True,archive_absence_visible=True)
                    for label in ('资料管理','离线回放','对照案例'):
                        page.get_by_role('tab',name=label).click()
                        expect(page.get_by_role('tabpanel',name=label)).to_be_visible()
                        expect(page.locator('[data-testid=stException]')).to_have_count(0)
                    page.screenshot(path=WORK/'flash-fresh-empty.png')
                    browser.close()
                result["chrome_empty_application"]=True
            finally:
                server.terminate()
                server.wait(timeout=15)
        command("regression","-m","pytest","-q","--tb=short","--junitxml",str(top/"test.xml"))
        suite=ET.parse(top/'test.xml').getroot().find('testsuite')
        for k in ['tests','errors','failures','skipped']:
            result[k]=int(suite.get(k))
        assert result["tests"]==252 and not any(result[k] for k in ["errors","failures","skipped"])
        result["source_hash_verified"]=True
        result["model_credentials_supplied"]=False
    (BASE/'clean-install.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8',newline='\n')
    print(result)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--wheels',type=Path)
    run(cli.parse_args().wheels)
