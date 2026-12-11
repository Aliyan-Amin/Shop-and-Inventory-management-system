# SAMPLE LEGACY SCRIPT, kept unchanged on purpose (see docs/quality/legacy_and_salvage.md).
# It was the quick script used to read the shopkeeper's exported paper-ledger CSV.
# Do not "clean it up" in place: characterization tests in tests/test_legacy.py pin its behaviour.
import sys
data = []
def load(f):
    global data
    data = []
    for l in open(f).readlines()[1:]:
        try:
            p = l.split(",")
            data.append((p[0].upper(), p[1], int(p[2])))
        except:
            pass
    return data
def total():
    t = 0
    for d in data: t = t + d[2]
    return t
if __name__ == "__main__":
    print(load(sys.argv[1]), total())
