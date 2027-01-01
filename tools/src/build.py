# Assembles one person: each recipe is a list of parts run in order in a shared namespace.
#   WHO=lisa|pearl|vincent python3 src/build.py
import os
WHO=os.environ.get('WHO','lisa')
R=dict(
 lisa='core skeleton subdiv materials neckline headskin hands smooth bodice sleeves shoes skirt hair veil shawl lashes eyes',
 pearl='core skeleton subdiv materials pearl_look headskin hands smooth bodice sleeves shoes skirt linen_collar pearl_jacket turban lashes eyes',
 vincent="core skeleton subdiv materials vincent_look headskin hands smooth sleeves boots linen_collar vincent_clothes shoulder_caps vincent_hair lashes eyes",
 pareja='core skeleton subdiv materials pareja_look headskin hands smooth sleeves boots pareja_clothes pareja_hair lashes eyes',
 durer='core skeleton subdiv materials durer_look headskin hands smooth sleeves boots durer_clothes shoulder_caps durer_hair lashes eyes',
 cecilia='core skeleton subdiv materials cecilia_look headskin hands smooth bodice sleeves shoes skirt shoulder_caps cecilia_hair lashes cecilia_extra eyes')
for s in R[WHO].split(): exec(compile(open(f'src/parts/{s}.py').read(),s+'.py','exec'),globals())
