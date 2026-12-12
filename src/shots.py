"""100 BPM. One beat is exactly 36 frames."""
# name, beats, source, source in seconds, small heading, display face
shots = [
 ('kualoa',8,'valley.mp4',0,'O ʻ A H U    /    H A W A I ʻ I','Kualoa Ranch'),
 ('ridge',6,'east.webm',.1,'F I L M E D   A T   K U A L O A','Jurassic Park   ·   Jumanji'),
 ('jump',6,'east.webm',7,'',''),
 ('pond',6,'valley.mp4',29,'F I L M E D   A T   K U A L O A','50 First Dates   ·   Kong: Skull Island'),
 ('ocean',4,'east.webm',16.7,'',''),
 ('pod',4,'4328537.mp4',.3,'',''),
 ('coast',5,'4782484.mp4',.25,'',''),
 ('beach',4,'7498768.mp4',1,'',''),
 ('hyatt',6,'air13.jpg',0,'W A I K Ī K Ī','Hyatt Regency'),
 ('city',8,'air16.jpg',0,'',''),
 ('island',12,'oahu.jpg',0,'',''),
 ('north',4,'haleiwa.webm',46.6,'N O R T H   S H O R E','Haleʻiwa'),
 ('surf',5,'15456590.mp4',.05,'',''),
 ('harbor',3,'haleiwa.webm',52.5,'',''),
 ('shop',3,'ice3.jpg',0,'',''),
 ('ice',3,'ice8.jpg',0,'H A L E ʻ I W A','Matsumoto Shave Ice'),
 ('dusk',8,'4782220.mp4',0,'',''),
]
frames = sum(s[1]*36 for s in shots)
