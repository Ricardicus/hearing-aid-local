# Direkttext

Dubbelklicka på **Start.command** i Finder. Låt Terminal vara öppet.
Öppna vid behov http://127.0.0.1:8765/ i Chrome.

1. Tryck på **Starta** och tillåt mikrofonen. Om det behövs, öppna Systeminställningar → Integritet och säkerhet → Mikrofon och tillåt webbläsaren.
2. Placera mikrofonen nära den som talar. Mätaren visar ljudnivån.
3. Bara den aktuella frasen visas. Den kan ändras medan personen talar och försvinner tre sekunder efter senaste uppdateringen. Ändra textstorlek med **A−** och **A+**.
4. **Stoppa** stänger mikrofonen. **Rensa** tar bort texten. Avsluta servern med Ctrl+C i Terminal.

Ljudet går från webbläsaren till en lokal server på din Mac. Programmet sparar varken ljud eller text på disk. Texten försvinner när sidan laddas om. Storleken sparas i webbläsaren. engine.log innehåller teknisk information om ljudbehandlingen.

Silero identifierar tal. [KB-Whisper Small](https://huggingface.co/KBLab/kb-whisper-small) (Q5_0) tolkar svenska i avsnitt på upp till nio sekunder. Ord kan bli fel eller falla bort, särskilt vid överlappande tal, bakgrundsljud och långa meningar utan pauser.

## Installation på nytt

Kör `bash build.sh` på en Mac med Apple Silicon, Xcode Command Line Tools, CMake och Python 3.9 eller senare. Första installationen hämtar whisper.cpp v1.7.6 och två modeller. Därefter fungerar programmet offline.

## Mikrofon

Justera **Förstärkning** medan du lyssnar. 100 % ger oförändrad nivå. Höj försiktigt vid svagt ljud och sänk om mätaren ofta slår i taket. Förstärkning ökar även bakgrundsljud. Inställningen sparas i webbläsaren och påverkar bara Direkttext.

För att byta mikrofon, tryck på **Stoppa**, välj enhet under **Mikrofon** och tryck på **Starta**. Webbläsaren kan behöva mikrofontillstånd innan alla enheter syns.
