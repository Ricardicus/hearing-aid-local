# Direkttext

Dubbelklicka på **Start.command** i Finder. Låt Terminal vara öppet.
Öppna vid behov http://127.0.0.1:8765/ i Chrome.

1. Tryck på **Starta** och tillåt mikrofonen. Om det behövs, öppna Systeminställningar → Integritet och säkerhet → Mikrofon och tillåt webbläsaren.
2. Placera mikrofonen nära den som talar. Mätaren visar ljudnivån.
3. Välj hur länge texten ska visas under **Textvisning**. Ändra textstorlek med **A−** och **A+**.
4. **Stoppa** stänger mikrofonen. **Rensa** tar bort texten. Avsluta servern med Ctrl+C i Terminal.

Ljudet går från webbläsaren till en lokal server på din Mac. Programmet sparar varken ljud eller text på disk. Texten försvinner när sidan laddas om. Webbläsaren kommer ihåg textvisning, tid för tystnad, textstorlek och förstärkning. engine.log innehåller teknisk information om ljudbehandlingen.

Silero identifierar tal. KB-Whisper tolkar svenska i avsnitt på upp till nio sekunder. Ord kan bli fel eller falla bort, särskilt vid överlappande tal, bakgrundsljud och långa meningar utan pauser.

## Välj talmodell

Tryck på **Stoppa**, välj modell under **KB-Whisper** högst upp och tryck på **Starta**. [Small](https://huggingface.co/KBLab/kb-whisper-small) är standard. Webbläsaren kommer ihåg ditt senaste val.

Alla modeller använder Q5_0. Tiny (30 MB) och Base (55 MB) passar om du vill ha kortare väntetid. Small (175 MB) är den ursprungliga modellen. Medium (539 MB) kräver mer arbetsminne.

Menyn visar modellfilens storlek i MB även när modellen är installerad. **Hämta** betyder att filen saknas. När du väljer modellen hämtas den från KBLab på Hugging Face och kontrolleras innan den används. Därefter kan du använda den utan internet.

## Textvisning

Du kan byta läge medan du lyssnar. Den senaste frasen visas i vitt. Orden kan ändras medan personen talar. Varje fras räknas bara en gång.

- **Auto · 3 sekunder** är förvalt. Bara den aktuella frasen visas. Den försvinner tre sekunder efter den senaste textuppdateringen.
- **Rensa vid tystnad** visar alla fraser tills mikrofonen har registrerat 2, 3, 5, 10 eller 30 sekunder utan tal. Välj tid under **Efter**. Texten rensas vid nästa analys av ljudet.
- **Senaste frasen** eller **Senaste 2–5, 10, 20 eller 50 fraserna** behåller det valda antalet även under pauser. Den pågående frasen ingår i antalet.
- **Tills jag rensar** behåller alla fraser på sidan. Bläddra upp för att läsa äldre text och tillbaka till slutet för att följa samtalet igen.

**Rensa** tar bort alla fraser direkt. Om du minskar antalet som visas tas äldre fraser bort. De kommer inte tillbaka om du höjer antalet igen.

## Installation på nytt

Kör `bash build.sh` på en Mac med Apple Silicon, Xcode Command Line Tools, CMake och Python 3.9 eller senare. Första installationen hämtar whisper.cpp v1.7.6 och två modeller. Därefter fungerar programmet offline.

## Mikrofon

Justera **Förstärkning** medan du lyssnar. 100 % ger oförändrad nivå. Höj försiktigt vid svagt ljud och sänk om mätaren ofta slår i taket. Förstärkning ökar även bakgrundsljud. Inställningen sparas i webbläsaren och påverkar bara Direkttext.

För att byta mikrofon, tryck på **Stoppa**, välj enhet under **Mikrofon** och tryck på **Starta**. Webbläsaren kan behöva mikrofontillstånd innan alla enheter syns.
