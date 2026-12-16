import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Sources(unittest.TestCase):
    def test_identity_and_profile(self):
        self.assertEqual(json.loads((ROOT / "Avarice/Avarice.json").read_text(encoding="utf-8-sig"))["InternalName"], "Avarice")
        profile = (ROOT / "Avarice/Configuration/Profile.cs").read_text(encoding="utf-8-sig")
        self.assertIn("public bool UseWrathCombo", profile)
        self.assertIn("public bool UseRotationSolver", profile)

    def test_live_resolver_with_fake_sources(self):
        code = (ROOT / "Avarice/Positional/Anticipation.cs").read_text(encoding="utf-8-sig")
        resolver = code[code.index("AnticipationHint hint;"):code.index("lastResolveFrame = frame;")]
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "Source.csproj").write_text("""<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>
<TargetFramework>net10.0</TargetFramework><OutputType>Exe</OutputType></PropertyGroup></Project>""")
            (d / "Program.cs").write_text("""
enum AnticipationHint { Empty, Wrath, Rsr, Combo }
class P {
    public static (bool UseWrathCombo,int x) currentProfile;
    public static (bool Available,int x) WrathComboWatcher;
    static bool wrath, rsr;
    static int guesses;
    static bool TryWrath(object target, out AnticipationHint h) { h=AnticipationHint.Wrath; return wrath; }
    static bool TryRotationSolver(out AnticipationHint h) { h=AnticipationHint.Rsr; return rsr; }
    static AnticipationHint FromCombo() { ++guesses; return AnticipationHint.Combo; }
    static AnticipationHint Resolve(object target) {
""" + resolver + """
        return hint;
    }
    static void Main() {
        for(int i=0;i<16;i++) {
            currentProfile.UseWrathCombo=(i&1)!=0;
            WrathComboWatcher.Available=(i&2)!=0;
            wrath=(i&7)==7;
            rsr=(i&8)!=0;
            guesses=0;
            var expected=wrath ? AnticipationHint.Wrath : rsr ? AnticipationHint.Rsr :
                (i&3)==3 ? AnticipationHint.Empty : AnticipationHint.Combo;
            if(Resolve(null)!=expected || guesses!=(expected==AnticipationHint.Combo ? 1 : 0))
                throw new System.Exception("Bad provider selection " + i);
        }
    }
}""")
            subprocess.run(["dotnet","run","--project",str(d / "Source.csproj")],check=True)
