"""The cut: (cut point, shot, transition kind, transition length, params). Transitions are centred on the cut point."""
CUT,DIS,BURN,WHIP,INK,FLASH,ZOOM,DIP,SMOKE=range(9)
EDIT=[(0,'s01',0,0,{}),(1.62,'s02',FLASH,.36,{}),(3.92,'s03',ZOOM,.40,{}),(5.86,'s04',BURN,.80,dict(q=(.60,.55))),(7.95,'s05',WHIP,.36,dict(dir=(1,0))),(10.35,'s06',CUT,0,{}),(12.06,'s07',DIP,.42,{}),
(13.95,'s08',BURN,.95,dict(q=(.52,.50))),(17.12,'s09a',WHIP,.34,dict(dir=(0,-1))),(18.34,'s09b',ZOOM,.42,{}),(20.55,'s10',SMOKE,.80,dict(dir=(0,1))),(23.34,'s11',CUT,0,{}),(26.10,'s12',WHIP,.32,dict(dir=(1,0))),
(28.22,'s13',DIP,.50,{}),(30.32,'s14',INK,.90,dict(q=(.5,.45))),(32.02,'s15',DIS,.40,{}),(33.60,'s16',SMOKE,.70,dict(dir=(1,0))),(35.42,'s17',WHIP,.32,dict(dir=(0,1))),(37.22,'s18',CUT,0,{}),(40.02,'s19',BURN,.85,dict(q=(.66,.42))),
(44.10,'s20',CUT,0,{}),(46.54,'s21',WHIP,.32,dict(dir=(1,0))),(48.80,'s22',INK,.80,dict(q=(.5,.5))),(51.02,'s23',ZOOM,.42,{}),(54.84,'s24',CUT,0,{}),(57.30,'s25',FLASH,.40,{}),(58.88,'s26',CUT,0,{}),(61.72,'s27',WHIP,.34,dict(dir=(-1,0))),
(64.22,'s28',FLASH,.32,{}),(66.60,'s29',WHIP,.32,dict(dir=(0,1))),(68.48,'s28',CUT,0,{}),(69.62,'s30',WHIP,.28,dict(dir=(0,-1))),(71.48,'s31',INK,.70,dict(q=(.55,.35))),(73.16,'s32',DIS,.60,{}),(75.56,'s33',ZOOM,.38,{}),
(77.44,'s34',CUT,0,{}),(81.18,'s35',DIP,.60,{}),(84.32,'s36',DIS,.50,{}),(86.84,'s37',DIP,.60,{}),(88.46,'s38',WHIP,.32,dict(dir=(1,0))),(89.92,'s39',CUT,0,{}),(91.42,'s40',DIS,.60,{}),(93.12,'s41',DIS,.50,{}),(95.04,'s42',INK,.60,dict(q=(.5,.42))),
(97.34,'s43',CUT,0,{}),(99.62,'s44',ZOOM,.40,{}),(103.24,'s45',CUT,0,{}),(105.88,'s46',BURN,.70,dict(q=(.5,.40))),(107.98,'s47',WHIP,.32,dict(dir=(1,0))),(109.54,'s48',SMOKE,.60,dict(dir=(1,0))),(112.14,'s49',DIP,.56,{}),(115.92,'s50',DIS,.90,{}),(118.44,'s51',CUT,0,{})]
def at(t):
    """-> (shot A, shot B|None, kind, progress, params)"""
    i=max(k for k in range(len(EDIT)) if EDIT[k][0]<=t+1e-9)
    if i+1<len(EDIT) and EDIT[i+1][3] and t>=EDIT[i+1][0]-EDIT[i+1][3]/2: n=EDIT[i+1]; return EDIT[i][1],n[1],n[2],(t-n[0])/n[3]+.5,n[4]
    c=EDIT[i]
    if i and c[3] and t<c[0]+c[3]/2: return EDIT[i-1][1],c[1],c[2],(t-c[0])/c[3]+.5,c[4]
    return c[1],None,0,0.,{}
