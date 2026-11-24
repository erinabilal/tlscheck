# TLSCheck Test Results
```text
============================= test session starts ==============================
platform darwin -- Python 3.9.6, pytest-8.4.2, pluggy-1.6.0 -- /Users/maidahtariq/tlscheck/venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/maidahtariq/tlscheck
collecting ... collected 5 items / 1 error

==================================== ERRORS ====================================
____________________ ERROR collecting tests/test_checker.py ____________________
ImportError while importing test module '/Users/maidahtariq/tlscheck/tests/test_checker.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9/importlib/__init__.py:127: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
tests/test_checker.py:2: in <module>
    from checker.service import check_service
checker/service.py:4: in <module>
    from checker.fetch import fetch_cert
E   ModuleNotFoundError: No module named 'checker.fetch'
=========================== short test summary info ============================
ERROR tests/test_checker.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.10s ===============================
```
