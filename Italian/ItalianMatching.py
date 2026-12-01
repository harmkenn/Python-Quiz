import html
import random
import re
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

# --- Page Setup ---
if __name__ == "__main__":
    st.set_page_config(page_title="Italian Language Arcade", layout="wide")

# --- Load custom phrase set: (English + Lit, Italian + Phonetic) ---
ITALIAN_PHRASES = [
    # --- 1. BASIC GREETINGS & FORMALITIES ---
    ("Hi / Bye", "Ciao\n[CHOW]"),
    ("Good morning / Good day\n[Good day]", "Buongiorno\n[bwon-JOHR-noh]"),
    ("Good evening\n[Good evening]", "Buonasera\n[bwon-ah-SEH-rah]"),
    ("Good night\n[Good night]", "Buonanotte\n[bwon-ah-NOHT-teh]"),
    ("Hello (polite / neutral)\n[Safe/Healthy]", "Salve\n[SAHL-veh]"),
    ("Goodbye\n[Until seeing each other again]", "Arrivederci\n[ahr-ree-veh-DEHR-chee]"),
    ("See you soon\n[To soon]", "A presto\n[ah PREHS-toh]"),
    ("See you later\n[To after]", "A dopo\n[ah DOH-poh]"),
    ("See you\n[Us we see]", "Ci vediamo\n[chee veh-DYAH-moh]"),
    ("Please\n[For favor]", "Per favore\n[pehr fah-VOH-reh]"),
    ("Thank you\n[Graces/Thanks]", "Grazie\n[GRAHT-syeh]"),
    ("Thank you very much\n[Thousand thanks]", "Grazie mille\n[GRAHT-syeh MEEL-leh]"),
    ("You're welcome\n[I pray/ask]", "Prego\n[PREH-goh]"),
    ("It's nothing / Don't mention it\n[Of nothing]", "Di niente\n[dee NYEHN-teh]"),
    ("Excuse me (formal)\n[Excuse (you)]", "Scusi\n[SKOO-zee]"),
    ("Excuse me / Sorry\n[Excuse (thou)]", "Scusa\n[SKOO-zah]"),
    ("Excuse me (to pass through)\n[Permission]", "Permesso\n[pehr-MEHS-soh]"),
    ("I'm sorry\n[To me it displeases]", "Mi dispiace\n[mee dees-PYAH-cheh]"),
    ("Yes", "Sì\n[SEE]"),
    ("No", "No\n[NOH]"),
    ("All right / OK\n[It goes well]", "Va bene\n[vah BEH-neh]"),
    ("Pleased to meet you\n[Pleasure]", "Piacere\n[pyah-CHEH-reh]"),
    ("Welcome\n[Well come]", "Benvenuto\n[behn-veh-NOO-toh]"),
    ("Have a good day\n[Good day-duration]", "Buona giornata\n[BWOH-nah johr-NAH-tah]"),
    ("Have a good evening\n[Good evening-duration]", "Buona serata\n[BWOH-nah seh-RAH-tah]"),
    ("Have a good trip\n[Good voyage]", "Buon viaggio\n[bwon VYAHD-joh]"),
    ("Have a good weekend\n[Good end week]", "Buon fine settimana\n[bwon FEE-neh seht-tee-MAH-nah]"),
    ("Have fun!\n[Good fun!]", "Buon divertimento!\n[bwon dee-vehr-tee-MEHN-toh]"),
    ("Happy birthday!\n[Good birthday!]", "Buon compleanno!\n[bwon kohm-pleh-AHN-noh]"),
    ("Congratulations!\n[Congratulations!]", "Congratulazioni!\n[kohn-grah-too-laht-SYOH-nee]"),

    # --- 2. GETTING TO KNOW SOMEONE & SMALL TALK ---
    ("How are you? (formal)\n[How stay (you)]", "Come sta?\n[KOH-meh STAH]"),
    ("How are you? (informal)\n[How stay (thou)]", "Come stai?\n[KOH-meh STHYE]"),
    ("How's it going?\n[How goes?]", "Come va?\n[KOH-meh VAH]"),
    ("I'm doing well, thank you\n[I stay well, thanks]", "Sto bene, grazie\n[stoh BEH-neh, GRAHT-syeh]"),
    ("And you? (formal)\n[And You?]", "E Lei?\n[eh LAY]"),
    ("And you? (informal)\n[And thou?]", "E tu?\n[eh TOO]"),
    ("What is your name? (informal)\n[How yourself call-you?]", "Come ti chiami?\n[KOH-meh tee KYAH-mee]"),
    ("What is your name? (formal)\n[How yourself call-You?]", "Come si chiama?\n[KOH-meh see KYAH-mah]"),
    ("My name is...\n[Myself I call...]", "Mi chiamo...\n[mee KYAH-moh]"),
    ("Where are you from? (informal)\n[Of where art-thou?]", "Di dove sei?\n[dee DOH-veh SAY]"),
    ("Where are you from? (formal)\n[Of where is-You?]", "Di dov'è?\n[dee doh-VEH]"),
    ("I am from...\n[I am of...]", "Sono di...\n[SOH-noh dee]"),
    ("How old are you?\n[How many years have-thou?]", "Quanti anni hai?\n[KWAHN-tee AHN-nee EYE]"),
    ("I am ... years old\n[I have ... years]", "Ho ... anni\n[OH ... AHN-nee]"),
    ("What do you do for a living?\n[What do-thou in the life?]", "Cosa fai nella vita?\n[KOH-zah FYE NEHL-lah VEE-tah]"),
    ("What's up?\n[What self says?]", "Cosa si dice?\n[KOH-zah see DEE-cheh]"),
    ("Everything is good\n[All well]", "Tutto bene\n[TOOT-toh BEH-neh]"),
    ("Not bad\n[Not there is bad]", "Non c'è male\n[nohn cheh MAH-leh]"),
    ("So-so\n[Like this like this]", "Così così\n[koh-ZEE koh-ZEE]"),
    ("Where do you live?\n[Where live-thou?]", "Dove abiti?\n[DOH-veh AH-bee-tee]"),
    ("I live in...\n[I live at...]", "Abito a...\n[AH-bee-toh ah]"),
    ("Are you here on vacation?\n[Art-thou here in vacation?]", "Sei qui in vacanza?\n[SAY kwee een vah-KAHN-tsah]"),
    ("I am here for work\n[I am here for work]", "Sono qui per lavoro\n[SOH-noh kwee pehr lah-VOH-roh]"),
    ("Do you have family here?\n[Hast-thou family here?]", "Hai famiglia qui?\n[EYE fah-MEEL-yah kwee]"),
    ("I am traveling alone\n[I stay traveling from alone]", "Sto viaggiando da solo/a\n[stoh vyahd-JAHN-doh dah SOH-loh/lah]"),
    ("Who are you with?\n[With whom art-thou?]", "Con chi sei?\n[kohn KEE SAY]"),
    ("I am here with my family\n[I am here with the my family]", "Sono qui con la mia famiglia\n[SOH-noh kwee kohn lah MEE-ah fah-MEEL-yah]"),
    ("I am here with friends\n[I am here with of the friends]", "Sono qui con degli amici\n[SOH-noh kwee kohn DEHL-yee ah-MEE-chee]"),
    ("Nice to talk to you\n[It was a pleasure to talk with thee]", "È stato un piacere parlare con te\n[eh STAH-toh oon pyah-CHEH-reh pahr-LAH-reh kohn TEH]"),
    ("Let's keep in touch\n[Hold ourselves in contact]", "Teniamoci in contatto\n[teh-NYAH-moh-chee een kohn-TAHT-toh]"),

    # --- 3. LANGUAGE & COMMUNICATION ---
    ("Do you speak English? (informal)\n[Speak-thou English?]", "Parli inglese?\n[PAHR-lee een-GLEH-zeh]"),
    ("Do you speak English? (formal)\n[Speaks-You English?]", "Parla inglese?\n[PAHR-lah een-GLEH-zeh]"),
    ("I speak a little Italian\n[I speak a little of Italian]", "Parlo un po' di italiano\n[PAHR-loh oon POH dee ee-tahl-YAH-noh]"),
    ("I don't speak Italian\n[Not I speak Italian]", "Non parlo italiano\n[nohn PAHR-loh ee-tahl-YAH-noh]"),
    ("I don't understand\n[Not I understand]", "Non capisco\n[nohn kah-PEES-koh]"),
    ("I understand\n[I understand]", "Capisco\n[kah-PEES-koh]"),
    ("Can you speak more slowly?\n[Can-You speak more slowly?]", "Può parlare più lentamente?\n[pwoh pahr-LAH-reh pyoo lehn-tah-MEHN-teh]"),
    ("Can you repeat that?\n[Can-thou repeat?]", "Puoi ripetere?\n[pwohy ree-PEH-teh-reh]"),
    ("How do you say ... in Italian?\n[How self says ... in Italian?]", "Come si dice ... in italiano?\n[KOH-meh see DEE-cheh ... een ee-tahl-YAH-noh]"),
    ("What does that mean?\n[What thing signifies?]", "Che cosa significa?\n[keh KOH-zah see-NYEE-fee-kah]"),
    ("Could you write it down, please?\n[Can-You write it, for favor?]", "Può scriverlo, per favore?\n[pwoh SKREE-vehr-loh, pehr fah-VOH-reh]"),
    ("How do you spell it?\n[How self writes?]", "Come si scrive?\n[KOH-meh see SKREE-veh]"),
    ("I am learning Italian\n[I stay learning the Italian]", "Sto imparando l'italiano\n[stoh eem-pah-RAHN-doh leet-ahl-YAH-noh]"),
    ("I got it / I understood\n[I have understood]", "Ho capito\n[oh kah-PEE-toh]"),
    ("I didn't get it\n[Not I have understood]", "Non ho capito\n[nohn oh kah-PEE-toh]"),
    ("Can you help me? (formal)\n[Can-You help me?]", "Può aiutarmi?\n[pwoh eye-oo-TAHR-mee]"),
    ("Can you help me? (informal)\n[Can-thou help me?]", "Puoi aiutarmi?\n[pwohy eye-oo-TAHR-mee]"),
    ("What did you say? (formal)\n[What has-You said?]", "Cosa ha detto?\n[KOH-zah ah DEHT-toh]"),
    ("What did you say? (informal)\n[What hast-thou said?]", "Cosa hai detto?\n[KOH-zah eye DEHT-toh]"),
    ("I have a question\n[I have a question]", "Ho una domanda\n[oh OO-nah doh-MAHN-dah]"),
    ("No problem\n[No problem]", "Nessun problema\n[nehs-SOON prohb-LEH-mah]"),
    ("It doesn't matter / Never mind\n[Not imports]", "Non importa\n[nohn eem-POHR-tah]"),
    ("I don't know\n[Not it I know]", "Non lo so\n[nohn loh SOH]"),
    ("I am sure of it\n[Of it I am sure]", "Ne sono sicuro/a\n[neh SOH-noh see-KOO-roh/rah]"),
    ("Are you sure?\n[Art-thou sure?]", "Sei sicuro/a?\n[SAY see-KOO-roh/rah]"),
    ("What is this called?\n[How self calls this?]", "Come si chiama questo?\n[KOH-meh see KYAH-mah KWEHS-toh]"),
    ("Could you speak a bit louder?\n[Can-thou speak a bit more strong?]", "Puoi parlare un po' più forte?\n[pwohy pahr-LAH-reh oon POH pyoo FOHR-teh]"),
    ("My Italian is not very good\n[The my Italian not is very good]", "Il mio italiano non è molto buono\n[eel MEE-oh ee-tahl-YAH-noh nohn eh MOHL-toh BWOH-noh]"),
    ("I understand a bit, but I can't speak well\n[I understand a bit, but not I speak well]", "Capisco un po', ma non parlo bene\n[kah-PEES-koh oon POH, mah nohn PAHR-loh BEH-neh]"),
    ("Thanks for your patience\n[Thanks for the patience]", "Grazie per la pazienza\n[GRAHT-syeh pehr lah paht-SYEHN-tsah]"),

    # --- 4. NAVIGATION & DIRECTIONS ---
    ("Where is... ?\n[Where is...?]", "Dov'è...?\n[doh-VEH]"),
    ("Where are...?\n[Where are...?]", "Dove sono...?\n[DOH-veh SOH-noh]"),
    ("Where is the bathroom?\n[Where is the bath?]", "Dov'è il bagno?\n[doh-VEH eel BAHN-yoh]"),
    ("Where is the station?\n[Where is the station?]", "Dov'è la stazione?\n[doh-VEH lah staht-SYOH-neh]"),
    ("Where is the bus stop?\n[Where is the stop of the bus?]", "Dov'è la fermata dell'autobus?\n[doh-VEH lah fehr-MAH-tah dehl-OW-toh-boos]"),
    ("To the right\n[At right]", "A destra\n[ah DEHS-trah]"),
    ("To the left\n[At left]", "A sinistra\n[ah see-NEES-trah]"),
    ("Straight ahead\n[Straight]", "Dritto\n[DREET-toh]"),
    ("Straight on / Keep going straight\n[Always straight]", "Sempre dritto\n[SEHM-preh DREET-toh]"),
    ("At the corner\n[At the corner]", "All'angolo\n[ahl-LAHN-goh-loh]"),
    ("Near\n[Near]", "Vicino\n[vee-CHEE-noh]"),
    ("Far\n[Far]", "Lontano\n[lohn-TAH-noh]"),
    ("Here\n[Here]", "Qui\n[KWEE]"),
    ("There\n[There / There]", "Lì / Là\n[LEE / LAH]"),
    ("Opposite / Facing\n[Of front to]", "Di fronte a\n[dee FROHN-teh ah]"),
    ("Next to\n[Alongside to]", "Accanto a\n[ahk-KAHN-toh ah]"),
    ("How do I get to...?\n[How arrive-I to...?]", "Come arrivo a...?\n[KOH-meh ahr-REE-voh ah]"),
    ("Is it nearby?\n[Is near?]", "È vicino?\n[eh vee-CHEE-noh]"),
    ("Is it far from here?\n[Is far from here?]", "È lontano da qui?\n[eh lohn-TAH-noh dah KWEE]"),
    ("I am lost\n[Myself I am lost]", "Mi sono perso / persa\n[mee SOH-noh PEHR-soh / PEHR-sah]"),
    ("Where is the entrance?\n[Where is the entry?]", "Dov'è l'ingresso?\n[doh-VEH leen-GREHS-soh]"),
    ("Where is the exit?\n[Where is the exit?]", "Dov'è l'uscita?\n[doh-VEH loo-SHEE-tah]"),
    ("Cross the street\n[Cross the street]", "Attraversa la strada\n[aht-trah-VEHR-sah lah STRAH-dah]"),
    ("Turn right at the traffic light\n[Turn at right at the traffic-light]", "Gira a destra al semaforo\n[JEE-rah ah DEHS-trah ahl seh-MAH-foh-roh]"),
    ("Take the first street on the left\n[Take the first street at left]", "Prendi la prima strada a sinistra\n[PREHN-dee lah PREE-mah STRAH-dah ah see-NEES-trah]"),
    ("Behind the building\n[Behind the building]", "Dietro l'edificio\n[DYEH-troh leh-dee-FEE-choh]"),
    ("In front of the church\n[Before at the church]", "Davanti alla chiesa\n[dah-VAHN-tee AHL-lah KYEH-zah]"),
    ("Between the two shops\n[Between the two shops]", "Tra i due negozi\n[trah ee DOO-eh neh-GOH-tsee]"),
    ("How many minutes on foot?\n[How many minutes at feet?]", "Quanti minuti a piedi?\n[KWAHN-tee mee-NOO-tee ah PYEH-dee]"),
    ("Is it safe to walk here?\n[Is safe to walk here?]", "È sicuro camminare qui?\n[eh see-KOO-roh kahm-mee-NAH-reh KWEE]"),

    # --- 5. TRAVEL, TRANSPORT & TICKETS ---
    ("Which platform?\n[Which track?]", "Quale binario?\n[KWAH-leh bee-NAH-ryoh]"),
    ("A ticket to..., please\n[A ticket for..., for favor]", "Un biglietto per..., per favore\n[oon beel-YEHT-toh pehr, pehr fah-VOH-reh]"),
    ("One way or round trip?\n[Only going or return?]", "Solo andata o ritorno?\n[SOH-loh ahn-DAH-tah oh ree-TOHR-noh]"),
    ("When does the train leave?\n[When departs the train?]", "Quando parte il treno?\n[KWAHN-doh PAHR-teh eel TREH-noh]"),
    ("When does the bus arrive?\n[When arrives the bus?]", "Quando arriva l'autobus?\n[KWAHN-doh ahr-REE-vah low-toh-boos]"),
    ("Is this seat free?\n[Is free this seat?]", "È libero questo posto?\n[eh LEE-beh-roh KWEHS-toh POHS-toh]"),
    ("Where can I validate my ticket?\n[Where can-I to-validate the ticket?]", "Dove posso convalidare il biglietto?\n[DOH-veh POHS-soh kohn-vah-lee-DAH-reh eel beel-YEHT-toh]"),
    ("Is there a delay?\n[There is a delay?]", "C'è un ritardo?\n[cheh oon ree-TAHR-doh]"),
    ("Which bus goes to the center?\n[Which bus goes in center?]", "Quale autobus va in centro?\n[KWAH-leh low-toh-boos vah een CHEHN-troh]"),
    ("Where do I get off?\n[Where must-I to-descend?]", "Dove devo scendere?\n[DOH-veh DEH-voh SHEHN-deh-reh]"),
    ("I need a taxi\n[I have need of a taxi]", "Ho bisogno di un taxi\n[oh bee-ZOHN-yoh dee oon TAHK-see]"),
    ("Please take me to this address\n[Me carry-You to this address, for favor]", "Mi porti a questo indirizzo, per favore\n[mee POHR-tee ah KWEHS-toh een-dee-REET-tsoh, pehr fah-VOH-reh]"),
    ("How much to go to the airport?\n[How much costs to go to the airport?]", "Quanto costa andare all'aeroporto?\n[KWAHN-toh KOHS-tah ahn-DAH-reh ahl-lah-eh-roh-POHR-toh]"),
    ("Stop here, please\n[Yourself stop-You here, for favor]", "Si fermi qui, per favore\n[see FEHR-mee kwee, pehr fah-VOH-reh]"),
    ("Where is the baggage claim?\n[Where is the withdrawal bags?]", "Dov'è il ritiro bagagli?\n[doh-VEH eel ree-TEE-roh bah-GAHL-yee]"),
    ("My luggage is lost\n[The my baggage is lost]", "Il mio bagaglio è smarrito\n[eel MEE-oh bah-GAHL-yoh eh smah-RREET-toh]"),
    ("I need to rent a car\n[Must-I to-rent a car]", "Devo noleggiare un'auto\n[DEH-voh noh-lehd-JAH-reh OO-now-toh]"),
    ("Where can I park?\n[Where can-I to-park?]", "Dove posso parcheggiare?\n[DOH-veh POHS-soh pahr-kehd-JAH-reh]"),
    ("Is parking free?\n[The parking is free?]", "Il parcheggio è gratuito?\n[eel pahr-KEHD-joh eh grah-TOO-ee-toh]"),
    ("Does this train stop in...?\n[This train stops in...?]", "Questo treno ferma a...?\n[KWEHS-toh TREH-noh FEHR-mah ah]"),

    # --- 6. DINING & DRINKING ---
    ("A table for two, please\n[A table for two, for favor]", "Un tavolo per due, per favore\n[oon TAH-voh-loh pehr DOO-eh, pehr fah-VOH-reh]"),
    ("Can I see the menu?\n[Can-I to-see the menu?]", "Posso vedere il menu?\n[POHS-soh veh-DEH-reh eel meh-NOO]"),
    ("I would like to order\n[I would wish to order]", "Vorrei ordinare\n[vohr-RAY ohr-dee-NAH-reh]"),
    ("I would like...\n[I would wish...]", "Vorrei...\n[vohr-RAY]"),
    ("I'll have...\n[I take...]", "Prendo...\n[PREHN-doh]"),
    ("What do you recommend?\n[What thing to us recommend-You?]", "Che cosa ci consiglia?\n[keh KOH-zah chee kohn-SEEL-yah]"),
    ("What is the dish of the day?\n[Which is the dish of the day?]", "Qual è il piatto del giorno?\n[kwahl EH eel PYAH-toh dehl JOHR-noh]"),
    ("An espresso, please\n[A coffee, for favor]", "Un caffè, per favore\n[oon kahf-FEH, pehr fah-VOH-reh]"),
    ("A cappuccino, please\n[A cappuccino, for favor]", "Un cappuccio, per favore\n[oon kahp-POOCH-choh, pehr fah-VOH-reh]"),
    ("A glass of water, please\n[A glass of water, for favor]", "Un bicchiere d'acqua, per favore\n[oon bee-KYEH-reh DAHK-wah, pehr fah-VOH-reh]"),
    ("Still or sparkling water?\n[Water natural or sparkling?]", "Acqua naturale o frizzante?\n[AHK-wah nah-too-RAH-leh oh freet-TZAHN-teh]"),
    ("House wine\n[Wine of the house]", "Vino della casa\n[VEE-noh DEHL-lah KAH-zah]"),
    ("A beer, please\n[A beer, for favor]", "Una birra, per favore\n[OO-nah BEER-rah, pehr fah-VOH-reh]"),
    ("The bill, please\n[The account, for favor]", "Il conto, per favore\n[eel KAHN-toh, pehr fah-VOH-reh]"),
    ("Can I pay by card?\n[Can-I to-pay with the card?]", "Posso pagare con la carta?\n[POHS-soh pah-GAH-reh kohn lah KAHR-tah]"),
    ("Do you accept credit cards?\n[Accept-you cards of credit?]", "Accettate carte di credito?\n[ahch-cheht-TAH-teh KAHR-teh dee CREH-dee-toh]"),
    ("In cash\n[In cash-money]", "In contanti\n[een kohn-TAHN-tee]"),
    ("It's my treat / I'm paying\n[Offer I]", "Offro io\n[OHF-froh EE-oh]"),
    ("Keep the change\n[Keep-You the remainder]", "Tenga il resto\n[TEHN-gah eel REHS-toh]"),
    ("It’s delicious!\n[It is delicious!]", "È delizioso!\n[eh deh-leet-SYOH-zoh]"),
    ("It is very good\n[It is very good]", "È molto buono\n[eh MOHL-toh BWOH-noh]"),
    ("I am vegetarian\n[I am vegetarian]", "Sono vegetariano/a\n[SOH-noh veh-jeh-tah-RYAH-noh/nah]"),
    ("I am vegan\n[I am vegan]", "Sono vegano/a\n[SOH-noh veh-GAH-noh/nah]"),
    ("I am allergic to...\n[I am allergic to...]", "Sono allergico/a a...\n[SOH-noh ahl-LEHR-jee-koh/kah ah]"),
    ("Gluten-free\n[Without gluten]", "Senza glutine\n[SEHN-tsah GLOO-tee-neh]"),
    ("Cheers!\n[Health!]", "Salute!\n[sah-LOO-teh]"),
    ("Enjoy your meal!\n[Good appetite!]", "Buon appetito!\n[bwon ahp-peh-TEE-toh]"),
    ("That's enough, thank you\n[Enough like this, thanks]", "Basta così, grazie\n[BAHS-tah koh-ZEE, GRAHT-syeh]"),
    ("Where is the rest room?\n[Where is the toilet?]", "Dov'è la toilette?\n[doh-VEH lah twah-LEHT]"),
    ("Can we have split bills?\n[Can-we to-have two accounts separated?]", "Possiamo avere due conti separati?\n[pohs-SYAH-moh ah-VEH-reh DOO-eh KAHN-tee seh-pah-RAH-tee]"),
    ("A glass of red / white wine\n[A glass of wine red / white]", "Un bicchiere di vino rosso / bianco\n[oon bee-KYEH-reh dee VEE-noh ROHS-soh / BYAHN-koh]"),
    ("Without ice, please\n[Without ice, for favor]", "Senza ghiaccio, per favore\n[SEHN-tsah GYAHCH-choh, pehr fah-VOH-reh]"),
    ("Could we have some bread?\n[Can-we to-have of the bread?]", "Possiamo avere del pane?\n[pohs-SYAH-moh ah-VEH-reh dehl PAH-neh]"),
    ("Is service included?\n[The service is included?]", "Il servizio è incluso?\n[eel sehr-VEET-syoh eh een-KLOO-zoh]"),
    ("I didn't order this\n[Not I have ordered this]", "Non ho ordinato questo\n[nohn oh ohr-dee-NAH-toh KWEHS-toh]"),
    ("Is it spicy?\n[Is spicy?]", "È piccante?\n[eh peek-KAHN-teh]"),
    ("Another one, please\n[An other, for favor]", "Un altro, per favore\n[oon AHL-troh, pehr fah-VOH-reh]"),
    ("Can I have a receipt?\n[Can-I to-have the receipt?]", "Posso avere la ricevuta?\n[POHS-soh ah-VEH-reh lah ree-cheh-VOO-tah]"),
    ("Is there a cover charge?\n[There is the cover-charge?]", "C'è il coperto?\n[cheh eel koh-PEHR-toh]"),
    ("To go / Takeaway\n[From transport]", "Da asporto\n[dah ahs-POHR-toh]"),

    # --- 7. SHOPPING & MONEY ---
    ("How much does it cost?\n[How much costs?]", "Quanto costa?\n[KWAHN-toh KOHS-tah]"),
    ("How much do these cost?\n[How much cost-they?]", "Quanto costano?\n[KWAHN-toh KOHS-tah-noh]"),
    ("It is too expensive\n[It is too dear]", "È troppo caro\n[eh TROHP-poh KAH-roh]"),
    ("Is there a discount?\n[There is a discount?]", "C'è uno sconto?\n[cheh OO-noh SKOHN-toh]"),
    ("I'm just looking, thank you\n[I stay only looking, thanks]", "Sto solo guardando, grazie\n[stoh SOH-loh gwahr-DAHN-doh, GRAHT-syeh]"),
    ("Can I try it on?\n[Can-I to-try-it?]", "Posso provarlo?\n[POHS-soh proh-VAHR-loh]"),
    ("Where is the fitting room?\n[Where is the dressing-room?]", "Dov'è il camerino?\n[doh-VEH eel kah-meh-REE-noh]"),
    ("Do you have a larger / smaller size?\n[Have-You a size more big / small?]", "Ha una taglia più grande / piccola?\n[ah OO-nah TAHL-yah pyoo GRAHN-deh / PEEK-koh-lah]"),
    ("I'll take it\n[It I take]", "Lo prendo\n[loh PREHN-doh]"),
    ("I don't want it\n[Not it I want]", "Non lo voglio\n[nohn loh VOHL-yoh]"),
    ("Do you have...?\n[Have-you...?]", "Avete...?\n[ah-VEH-teh]"),
    ("What time do you close?\n[At what hour close-you?]", "A che ora chiudete?\n[ah keh OH-rah kyoo-DEH-teh]"),
    ("What time do you open?\n[At what hour open-you?]", "A che ora aprite?\n[ah keh OH-rah ah-PREE-teh]"),
    ("Is it open?\n[Is open?]", "È aperto?\n[eh ah-PEHR-toh]"),
    ("Is it closed?\n[Is closed?]", "È chiuso?\n[eh KYOO-zoh]"),
    ("Where is the ATM?\n[Where is the bank-machine?]", "Dov'è il bancomat?\n[doh-VEH eel BAHN-koh-maht]"),
    ("Receipt, please\n[Receipt, for favor]", "Scontrino, per favore\n[skohn-TREE-noh, pehr fah-VOH-reh]"),
    ("Can I have a bag?\n[Can-I to-have a bag?]", "Posso avere un sacchetto?\n[POHS-soh ah-VEH-reh oon sahks-KEHT-toh]"),
    ("Do you have my size?\n[Have-you the my size?]", "Avete la mia taglia?\n[ah-VEH-teh lah MEE-ah TAHL-yah]"),
    ("What brand is it?\n[What brand is?]", "Che marca è?\n[keh MAHR-kah eh]"),
    ("Can we pay separately?\n[Can-we to-pay separately?]", "Possiamo pagare separatamente?\n[pohs-SYAH-moh pah-GAH-reh seh-pah-rah-tah-MEHN-teh]"),
    ("Do you have change?\n[Have-you the remainder?]", "Avete il resto?\n[ah-VEH-teh eel REHS-toh]"),
    ("Is it on sale?\n[Is in sale/discount?]", "È in saldo?\n[eh een SAHL-doh]"),
    ("Where can I buy...?\n[Where can-I to-buy...?]", "Dove posso comprare...?\n[DOH-veh POHS-soh kohm-PRAH-reh]"),
    ("It's good quality\n[It is of good quality]", "È di buona qualità\n[eh dee BWOH-nah kwah-lee-TAH]"),
    ("I'm looking for...\n[I stay searching...]", "Sto cercando...\n[stoh chehr-KAHN-doh]"),
    ("Can I pay with contactless?\n[Can-I to-pay contactless?]", "Posso pagare contactless?\n[POHS-soh pah-GAH-reh kohn-tahkt-lehs]"),
    ("Do you have another color?\n[Of it have-you an other color?]", "Ne avete un altro colore?\n[neh ah-VEH-teh oon AHL-troh koh-LOH-reh]"),
    ("Can I exchange this?\n[Can-I to-change-it?]", "Posso cambiarlo?\n[POHS-soh kahm-BYAHR-loh]"),
    ("I'd like a refund\n[I would wish a refund]", "Vorrei un rimborso\n[vohr-RAY oon reem-BOHR-soh]"),

    # --- 8. ACCOMMODATIONS & HOTELS ---
    ("I have a reservation\n[I have a reservation]", "Ho una prenotazione\n[oh OO-nah preh-noh-taht-SYOH-neh]"),
    ("Under the name...\n[At name of...]", "A nome di...\n[ah NOH-meh dee]"),
    ("Do you have a vacant room?\n[Have-you a room free?]", "Avete una camera libera?\n[ah-VEH-teh OO-nah KAH-meh-rah LEE-beh-rah]"),
    ("For how many nights?\n[For how-many nights?]", "Per quante notti?\n[pehr KWAHN-teh NOHT-tee]"),
    ("For one night / two nights\n[For one night / two nights]", "Per una notte / due notti\n[pehr OO-nah NOHT-teh / DOO-eh NOHT-tee]"),
    ("Single / Double room\n[Room single / double]", "Camera singola / doppia\n[KAH-meh-rah SEEN-goh-lah / DOHP-pyah]"),
    ("With a double bed\n[With bed matrimonial]", "Con letto matrimoniale\n[kohn LEHT-toh mah-tree-moh-NYAH-leh]"),
    ("Is breakfast included?\n[The breakfast is included?]", "La colazione è inclusa?\n[lah koh-laht-SYOH-neh eh een-KLOO-zah]"),
    ("What time is check-out?\n[At what hour is the check-out?]", "A che ora è il check-out?\n[ah keh OH-rah eh eel chehk-owt]"),
    ("Can I leave my luggage here?\n[Can-I to-leave the baggages here?]", "Posso lasciare i bagagli qui?\n[POHS-soh lah-SHAH-reh ee bah-GAHL-yee KWEE]"),
    ("The key, please\n[The key, for favor]", "La chiave, per favore\n[lah KYAH-veh, pehr fah-VOH-reh]"),
    ("The air conditioning doesn't work\n[The air conditioned not works]", "L'aria condizionata non funziona\n[LAH-ryah kohn-dee-tsyoh-NAH-tah nohn foon-TSYOH-nah]"),
    ("There is no hot water\n[Not there is water hot]", "Non c'è acqua calda\n[nohn cheh AHK-wah KAHL-dah]"),
    ("What is the Wi-Fi password?\n[Which is the password of the Wi-Fi?]", "Qual è la password del Wi-Fi?\n[kwahl eh lah pahs-woohrd dehl wee-fee]"),
    ("Could I have an extra towel?\n[Can-I to-have a towel in more?]", "Posso avere un asciugamano in più?\n[POHS-soh ah-VEH-reh oon ah-shoo-gah-MAH-noh een pyoo]"),
    ("Where is the elevator?\n[Where is the elevator?]", "Dov'è l'ascensore?\n[doh-VEH lah-shehn-SOH-reh]"),
    ("It's very noisy\n[It is very noisy]", "È molto rumoroso\n[eh MOHL-toh roo-moh-ROH-zoh]"),
    ("Can you wake me up at 7?\n[Can-You wake-me at seven?]", "Può svegliarmi alle sette?\n[pwoh zvehl-YAHR-mee AHL-leh SEHT-teh]"),
    ("Is there a safe in the room?\n[There is a safe-box in room?]", "C'è una cassaforte in camera?\n[cheh OO-nah kahs-sah-FOHR-teh een KAH-meh-rah]"),
    ("I had a great stay\n[Myself I found very-well]", "Mi sono trovato/a benissimo\n[mee SOH-noh troh-VAH-toh/tah beh-NEES-see-moh]"),

    # --- 9. TIME, DATES & WEATHER ---
    ("What time is it?\n[What hour is?]", "Che ora è?\n[keh OH-rah eh]"),
    ("It is one o'clock\n[It is the one]", "È l'una\n[eh LOO-nah]"),
    ("It is two / three / four o'clock\n[They are the two / three / four]", "Sono le due / tre / quattro\n[SOH-noh leh DOO-eh / TREH / KWAHT-troh]"),
    ("Today\n[Today]", "Oggi\n[OHD-jee]"),
    ("Tomorrow\n[Tomorrow]", "Domani\n[doh-MAH-nee]"),
    ("Yesterday\n[Yesterday]", "Ieri\n[YEH-ree]"),
    ("Tonight / This evening\n[This-evening]", "Stasera\n[stah-SEH-rah]"),
    ("This morning\n[This-morning]", "Stamattina\n[stah-maht-TEE-nah]"),
    ("Afternoon\n[After-noon]", "Pomeriggio\n[poh-meh-REED-joh]"),
    ("Now\n[Now]", "Adesso\n[ah-DEHS-soh]"),
    ("Later\n[More late]", "Più tardi\n[pyoo TAHR-dee]"),
    ("Before\n[Before]", "Prima\n[PREE-mah]"),
    ("After\n[After]", "Dopo\n[DOH-poh]"),
    ("Early / Soon\n[Early]", "Presto\n[PREHS-toh]"),
    ("Late\n[Late]", "Tardi\n[TAHR-dee]"),
    ("The weekend\n[The end week]", "Il fine settimana\n[eel FEE-neh seht-tee-MAH-nah]"),
    ("What day is today?\n[What day is today?]", "Che giorno è oggi?\n[keh JOHR-noh eh OHD-jee]"),
    ("At what time?\n[At what hour?]", "A che ora?\n[ah keh OH-rah]"),
    ("In a short while\n[Between little]", "Tra poco\n[trah POH-koh]"),
    ("Always / Never\n[Always / Never]", "Sempre / Mai\n[SEHM-preh / MYE]"),
    ("See you tomorrow\n[To tomorrow]", "A domani\n[ah doh-MAH-nee]"),
    ("Yesterday evening\n[Yesterday evening]", "Ieri sera\n[YEH-ree SEH-rah]"),
    ("Next week\n[The week next]", "La settimana prossima\n[lah seht-tee-MAH-nah PROHS-see-mah]"),
    ("Last week\n[The week last]", "La settimana scorsa\n[lah seht-tee-MAH-nah SKOHR-sah]"),
    ("What's the weather like?\n[What weather makes-it?]", "Che tempo fa?\n[keh TEHM-poh FAH]"),
    ("It's nice weather\n[It makes beautiful weather]", "Fa bel tempo\n[fah behl TEHM-poh]"),
    ("It's cold / hot\n[It makes cold / hot]", "Fa freddo / caldo\n[fah FREHD-doh / KAHL-doh]"),
    ("It's raining\n[It stays raining]", "Sta piovendo\n[stah pyoh-VEHN-doh]"),
    ("It's sunny\n[There is the sun]", "C'è il sole\n[cheh eel SOH-leh]"),
    ("It's windy\n[There is wind]", "C'è vento\n[cheh VEHN-toh]"),

    # --- 10. EMERGENCIES, MEDICAL & SAFETY ---
    ("Help!\n[Help!]", "Aiuto!\n[ah-YOO-toh]"),
    ("Call the police!\n[Call-You the police!]", "Chiami la polizia!\n[KYAH-mee lah poh-leet-SEE-ah]"),
    ("Call an ambulance!\n[Call-You an ambulance!]", "Chiami un'ambulanza!\n[KYAH-mee oon-ahm-boo-LAHN-tsah]"),
    ("I need a doctor\n[I have need of a doctor]", "Ho bisogno di un medico\n[oh bee-ZOHN-yoh dee oon MEH-dee-koh]"),
    ("Where is the hospital?\n[Where is the hospital?]", "Dov'è l'ospedale?\n[doh-VEH lohs-peh-DAH-leh]"),
    ("Where is the pharmacy?\n[Where is the pharmacy?]", "Dov'è la farmacia?\n[doh-VEH lah fahr-mah-CHEE-ah]"),
    ("I feel sick\n[Myself I feel ill]", "Mi sento male\n[mee SEHN-toh MAH-leh]"),
    ("I have pain here\n[I have pain here]", "Ho dolore qui\n[oh doh-LOH-reh KWEE]"),
    ("Watch out! / Be careful!\n[Attentive!]", "Attento! / Attenta!\n[aht-TEHN-toh / aht-TEHN-tah]"),
    ("I lost my passport\n[I have lost the my passport]", "Ho perso il mio passaporto\n[oh PEHR-soh eel MEE-oh pahs-sah-POHR-toh]"),
    ("I lost my phone\n[I have lost the phone]", "Ho perso il telefono\n[oh PEHR-soh eel teh-LEH-foh-noh]"),
    ("There has been an accident\n[There has been an accident]", "C'è stato un incidente\n[cheh STAH-toh oon een-chee-DEHN-teh]"),
    ("Emergency\n[Emergency]", "Emergenza\n[eh-mehr-JEHN-tsah]"),
    ("I am unwell\n[I stay ill]", "Sto male\n[stoh MAH-leh]"),
    ("Go away!\n[Go away!]", "Vai via!\n[vye VEE-ah]"),
    ("I was robbed\n[I was robbed]", "Sono stato/a derubato/a\n[SOH-noh STAH-toh/tah deh-roo-BAH-toh/tah]"),
    ("Where is the police station?\n[Where is the police-station?]", "Dov'è la questura?\n[doh-VEH lah kwehs-TOO-rah]"),
    ("I have a fever\n[I have the fever]", "Ho la febbre\n[oh lah FEHB-breh]"),
    ("I need medicine for...\n[I have need of a medicine for...]", "Ho bisogno di una medicina per...\n[oh bee-ZOHN-yoh dee OO-nah meh-dee-CHEE-nah pehr]"),
    ("I am allergic to penicillin\n[I am allergic to-the penicillin]", "Sono allergico/a alla penicillina\n[SOH-noh ahl-LEHR-jee-koh/kah AHL-lah peh-nee-cheel-LEE-nah]"),
    ("My head hurts\n[To-me makes pain the head]", "Mi fa male la testa\n[mee fah MAH-leh lah TEHS-tah]"),
    ("My stomach hurts\n[To-me makes pain the stomach]", "Mi fa male lo stomaco\n[mee fah MAH-leh loh STOH-mah-koh]"),
    ("Call a doctor, please\n[Call-You a doctor, for favor]", "Chiami un medico, per favore\n[KYAH-mee oon MEH-dee-koh, pehr fah-VOH-reh]"),
    ("Stop, thief!\n[To-the thief!]", "Al ladro!\n[ahl LAH-droh]"),
    ("I lost my wallet\n[I have lost the wallet]", "Ho perso il portafoglio\n[oh PEHR-soh eel pohr-tah-FOHL-yoh]"),

    # --- 11. TECHNOLOGY & PHONES ---
    ("Is there Wi-Fi here?\n[There is the Wi-Fi here?]", "C'è il Wi-Fi qui?\n[cheh eel wee-fee KWEE]"),
    ("Can I charge my phone here?\n[Can-I to-charge the phone here?]", "Posso caricare il telefono qui?\n[POHS-soh kah-ree-KAH-reh eel teh-LEH-foh-noh KWEE]"),
    ("Do you have a phone charger?\n[Hast-thou a battery-charger?]", "Hai un caricabatterie?\n[EYE oon kah-ree-kah-baht-teh-REE-eh]"),
    ("Where can I buy a SIM card?\n[Where can-I to-buy a SIM?]", "Dove posso comprare una SIM?\n[DOH-veh POHS-soh kohm-PRAH-reh OO-nah SEEM]"),
    ("There is no signal\n[Not there is field]", "Non c'è campo\n[nohn cheh KAHM-poh]"),
    ("My phone is dead\n[The my phone is discharged]", "Il mio telefono è scarico\n[eel MEE-oh teh-LEH-foh-noh eh SKAH-ree-koh]"),
    ("What is the phone number?\n[Which is the number of phone?]", "Qual è il numero di telefono?\n[kwahl eh eel NOO-meh-roh dee teh-LEH-foh-noh]"),
    ("Can I take a picture?\n[Can-I to-make a photo?]", "Posso fare una foto?\n[POHS-soh FAH-reh OO-nah FOH-toh]"),
    ("Would you take a picture of us?\n[To-us makes-You a photo, for favor?]", "Ci fa una foto, per favore?\n[chee fah OO-nah FOH-toh, pehr fah-VOH-reh]"),
    ("Send me a message\n[Send-me a message]", "Mandami un messaggio\n[MAHN-dah-mee oon mehs-SAHD-joh]"),

    # --- 12. EXPRESSING OPINIONS, FEELINGS & NEEDS ---
    ("I like it\n[To-me it pleases]", "Mi piace\n[mee PYAH-cheh]"),
    ("I don't like it\n[Not to-me it pleases]", "Non mi piace\n[nohn mee PYAH-cheh]"),
    ("I love it!\n[It I adore! / To-me it pleases very-much!]", "Lo adoro! / Mi piace tantissimo!\n[loh ah-DOH-roh / mee PYAH-cheh tahn-TEES-see-moh]"),
    ("I agree\n[I am of agreement]", "Sono d'accordo\n[SOH-noh dahk-KOHR-doh]"),
    ("I disagree\n[Not I am of agreement]", "Non sono d'accordo\n[nohn SOH-noh dahk-KOHR-doh]"),
    ("I think that...\n[I think that...]", "Penso che...\n[PEHN-soh keh]"),
    ("In my opinion\n[According to me]", "Secondo me\n[seh-KOHN-doh MEH]"),
    ("I need...\n[I have need of...]", "Ho bisogno di...\n[oh bee-ZOHN-yoh dee]"),
    ("I want...\n[I want...]", "Voglio...\n[VOHL-yoh]"),
    ("I don't care\n[Not to-me of-it matters]", "Non me ne importa\n[nohn meh neh eem-POHR-tah]"),
    ("I'm tired\n[I am tired]", "Sono stanco/a\n[SOH-noh STAHN-koh/kah]"),
    ("I'm hungry\n[I have hunger]", "Ho fame\n[oh FAH-meh]"),
    ("I'm thirsty\n[I have thirst]", "Ho sete\n[oh SEH-teh]"),
    ("I'm cold / hot\n[I have cold / heat]", "Ho freddo / caldo\n[oh FREHD-doh / KAHL-doh]"),
    ("I'm sleepy\n[I have sleepiness]", "Ho sonno\n[oh SOHN-noh]"),
    ("I'm busy\n[I am occupied]", "Sono occupato/a\n[SOH-noh ohk-koo-PAH-toh/tah]"),
    ("I'm ready\n[I am ready]", "Sono pronto/a\n[SOH-noh PROHN-toh/tah]"),
    ("I am happy\n[I am happy]", "Sono contento/a\n[SOH-noh kohn-TEHN-toh/tah]"),
    ("I am sad\n[I am sad]", "Sono triste\n[SOH-noh TREES-teh]"),
    ("Don't worry\n[Not thyself worry-thou / Not Yourself worry-You]", "Non ti preoccupare / Non si preoccupi\n[nohn tee preh-ohk-koo-PAH-reh / nohn see preh-OHK-koo-pee]"),

    # --- 13. IDIOMS, SLANG & EXPRESSIONS ---
    ("How wonderful!\n[What beautiful!]", "Che bello!\n[keh BEHL-loh]"),
    ("What a pity! / What a shame!\n[What sin/pity!]", "Che peccato!\n[keh pehk-KAH-toh]"),
    ("Oh my goodness!\n[My mama!]", "Mamma mia!\n[MAHM-mah MEE-ah]"),
    ("Good luck!\n[Into mouth of-the wolf!]", "In bocca al lupo!\n[een BOHK-kah ahl LOO-poh]"),
    ("Response to 'In bocca al lupo'\n[May-he die, the wolf!]", "Crepi il lupo!\n[KREH-pee eel LOO-poh]"),
    ("Makes sense / Sounds good\n[There it stays]", "Ci sta\n[chee STAH]"),
    ("Thank goodness!\n[Less bad!]", "Meno male!\n[MEH-noh MAH-leh]"),
    ("I wish! / If only!\n[Maybe! / If only!]", "Magari!\n[mah-GAH-ree]"),
    ("Come on! / Stop it!\n[Give!]", "Dai!\n[DYE]"),
    ("I don't know / Beats me!\n[(Sound of indifference)]", "Boh!\n[BOH]"),
    ("I can't wait\n[Not I see the hour]", "Non vedo l'ora\n[nohn VEH-doh LOH-rah]"),
    ("To be in a bad mood\n[To have the moon crooked]", "Avere la luna storta\n[ah-VEH-reh lah LOO-nah SKOHR-tah]"),
    ("To kill two birds with one stone\n[To take two pigeons with one fava-bean]", "Prendere due piccioni con una fava\n[PREHN-deh-reh DOO-eh pee-CHOH-nee kohn OO-nah FAH-vah]"),
    ("The sweetness of doing nothing\n[The sweet doing nothing]", "La dolce far niente\n[lah DOHL-cheh fahr NYEHN-teh]"),
    ("What a mess!\n[What casino/mess!]", "Che casino!\n[keh kah-ZEE-noh]"),
    ("Are you kidding?\n[But art-thou joking?]", "Ma stai scherzando?\n[mah stye skehr-ZAHN-doh]"),
    ("Whatever! / Forget it!\n[Leave to lose!]", "Lascia perdere!\n[LAH-shah PEHR-deh-reh]"),
    ("Exactly!\n[Exact!]", "Esatto!\n[eh-ZAHT-toh]"),
    ("Fingers crossed!\n[We cross the fingers!]", "Incrociamo le dita!\n[een-kroh-CHAH-moh leh DEE-tah]"),
    ("To cost an arm and a leg\n[To cost an eye of-the head]", "Costare un occhio della testa\n[kohs-TAH-reh oon OHK-kyoh DEHL-lah TEHS-tah]"),
    ("To hit the nail on the head\n[To hit in-the mark]", "Colpire nel segno\n[kohl-PEE-reh nehl SEHN-yoh]"),
    ("It's not a big deal\n[Not it is the end of-the world]", "Non è la fine del mondo\n[nohn eh lah FEE-neh dehl MOHN-doh]"),
    ("Out of the blue\n[At the sudden]", "All'improvviso\n[ahl-leem-prohv-VEE-zoh]"),
    ("Speak of the devil\n[Speak-thou of-the devil and sprout-they the horns]", "Parli del diavolo e spuntano le corna\n[PAHR-lee dehl DYAH-voh-loh eh SPOON-tah-noh leh KOHR-nah]"),
    ("I'm exhausted / dead tired\n[I am destroyed]", "Sono distrutto/a\n[SOH-noh dee-STROO-toh/tah]"),

    # --- 14. EVERYDAY CONVERSATION & FILLERS ---
    ("Of course\n[Certainly]", "Certo\n[CHEHR-toh]"),
    ("Really?\n[Truly?]", "Davvero?\n[dahv-VEH-roh]"),
    ("Wait a moment\n[Wait a moment]", "Aspetta un attimo\n[ahs-PEHT-tah oon AHT-tee-moh]"),
    ("Let's go!\n[We go!]", "Andiamo!\n[ahn-DYAH-moh]"),
    ("It depends\n[It depends]", "Dipende\n[dee-PEHN-deh]"),
    ("I think so\n[I believe of yes]", "Credo di sì\n[KREH-doh dee SEE]"),
    ("I don't think so\n[I believe of no]", "Credo di no\n[KREH-doh dee NOH]"),
    ("Maybe later\n[Maybe more late]", "Forse più tardi\n[FOHR-seh pyoo TAHR-dee]"),
    ("At last! / Finally!\n[Finally!]", "Finalmente!\n[fee-nahl-MEHN-teh]"),
    ("You're right\n[Hast-thou reason]", "Hai ragione\n[EYE rah-JOH-neh]"),
    ("I'm just joking\n[I stay joking]", "Sto scherzando\n[stoh skehr-TSAHN-doh]"),
    ("What happened?\n[What thing is happened?]", "Che cosa è successo?\n[keh KOH-zah eh sooch-CHEHS-soh]"),
    ("Just in case\n[Not self knows never]", "Non si sa mai\n[nohn see SAH MYE]"),
    ("By the way\n[At purpose]", "A proposito\n[ah proh-POH-zee-toh]"),
    ("In any case\n[In every case]", "In ogni caso\n[een OHN-yee KAH-zoh]"),
    ("More or less\n[More or less]", "Più o meno\n[pyoo oh MEH-noh]"),
    ("Step by step\n[Little to-the time]", "Poco alla volta\n[POH-koh AHL-lah VOHL-tah]"),
    ("On purpose\n[On-purpose]", "Apposta\n[ahp-POHS-tah]"),
    ("As soon as possible\n[The more soon possible]", "Il più presto possibile\n[eel pyoo PREHS-toh pohs-SEE-bee-leh]"),
    ("Good idea!\n[Good idea!]", "Buona idea!\n[BWOH-nah ee-DEH-ah]"),
    ("That works for me\n[For me it goes well]", "Per me va bene\n[pehr MEH vah BEH-neh]"),
    ("How come?\n[How never?]", "Come mai?\n[KOH-meh MYE]"),
    ("Seriously?\n[On-the serious?]", "Sul serio?\n[sool SEH-ryoh]"),
    ("No way!\n[Not it is possible!]", "Non è possibile!\n[nohn eh pohs-SEE-bee-leh]"),
    ("Actually / To tell the truth\n[At say the truth]", "A dire la verità\n[ah DEE-reh lah veh-ree-TAH]"),

    # --- 15. DAILY ROUTINE & AT HOME ---
    ("I wake up early\n[Myself I wake early]", "Mi sveglio presto\n[mee ZVEHL-yoh PREHS-toh]"),
    ("I have to go to sleep\n[I must go to sleep]", "Devo andare a dormire\n[DEH-voh ahn-DAH-reh ah dohr-MEE-reh]"),
    ("I'm making coffee\n[I make the coffee]", "Faccio il caffè\n[FAHT-choh eel kahf-FEH]"),
    ("What's for dinner?\n[What self eats for dinner?]", "Cosa si mangia a cena?\n[KOH-zah see MAHN-jah ah CHEH-nah]"),
    ("I'm going home\n[I go at house]", "Vado a casa\n[VAH-doh ah KAH-zah]"),
    ("I'm at home\n[I am at house]", "Sono a casa\n[SOH-noh ah KAH-zah]"),
    ("I'm leaving the house\n[I exit from house]", "Esco di casa\n[EHS-koh dee KAH-zah]"),
    ("I'll be right back\n[I return immediately]", "Torno subito\n[TOHR-noh SOO-bee-toh]"),
    ("I'm taking a shower\n[I make the shower]", "Faccio la doccia\n[FAHT-choh lah DOHT-chah]"),
    ("I'm getting ready\n[Myself I prepare]", "Mi preparo\n[mee preh-PAH-roh]"),
    ("Turn on the light\n[Light the light]", "Accendi la luce\n[ahch-CHEHN-dee lah LOO-cheh]"),
    ("Turn off the light\n[Extinguish the light]", "Spegni la luce\n[SPEHN-yee lah LOO-cheh]"),
    ("Open the window\n[Open the window]", "Apri la finestra\n[AH-pree lah fee-NEHS-trah]"),
    ("Close the door\n[Close the door]", "Chiudi la porta\n[KYOO-dee lah POHR-tah]"),
    ("Where are my keys?\n[Where are the my keys?]", "Dove sono le mie chiavi?\n[DOH-veh SOH-noh leh MEE-eh KYAH-vee]"),
    ("I need to buy groceries\n[I must make the shopping]", "Devo fare la spesa\n[DEH-voh FAH-reh lah SPEH-zah]"),
    ("I'm cooking dinner\n[I prepare the dinner]", "Preparo la cena\n[preh-PAH-roh lah CHEH-nah]"),
    ("Dinner is ready\n[The dinner is ready]", "La cena è pronta\n[lah CHEH-nah eh PROHN-tah]"),
    ("Let's wash the dishes\n[We wash the plates]", "Laviamo i piatti\n[lah-VYAH-moh ee PYAHT-tee]"),
    ("I have to clean the kitchen\n[I must clean the kitchen]", "Devo pulire la cucina\n[DEH-voh poo-LEE-reh lah koo-CHEE-nah]"),
    ("Have you had breakfast?\n[Hast-thou made breakfast?]", "Hai fatto colazione?\n[EYE FAHT-toh koh-laht-SYOH-neh]"),
    ("Have you had lunch?\n[Hast-thou lunched?]", "Hai pranzato?\n[EYE prahn-TSAH-toh]"),
    ("Make yourself at home\n[Make as if you-were at house your]", "Fai come se fossi a casa tua\n[FYE KOH-meh seh FOHS-see ah KAH-zah TOO-ah]"),
    ("Sweet dreams\n[Good dreams]", "Sogni d'oro\n[SOHN-yee DOH-roh]"),
    ("Did you sleep well?\n[Hast-thou slept well?]", "Hai dormito bene?\n[EYE dohr-MEE-toh BEH-neh]"),

    # --- 16. WORK, STUDY & PLANS ---
    ("I'm running late\n[I am in delay]", "Sono in ritardo\n[SOH-noh een ree-TAHR-doh]"),
    ("I'm on time\n[I am in time]", "Sono in orario\n[SOH-noh een oh-RAH-ryoh]"),
    ("I have a meeting\n[I have a meeting]", "Ho una riunione\n[oh OO-nah ree-oo-NYOH-neh]"),
    ("I'm working from home\n[I work from house]", "Lavoro da casa\n[lah-VOH-roh dah KAH-zah]"),
    ("Let's take a break\n[We make a pause]", "Facciamo una pausa\n[faht-CHAH-moh OO-nah POW-zah]"),
    ("I have a lot to do\n[I have very-much to do]", "Ho molto da fare\n[oh MOHL-toh dah FAH-reh]"),
    ("I'm free today\n[I am free today]", "Sono libero/a oggi\n[SOH-noh LEE-beh-roh/rah OHD-jee]"),
    ("I don't have time\n[Not I have time]", "Non ho tempo\n[nohn oh TEHM-poh]"),
    ("What are your plans?\n[What plans hast-thou?]", "Che programmi hai?\n[keh proh-GRAHM-mee EYE]"),
    ("What are you doing tonight?\n[What do-thou this-evening?]", "Cosa fai stasera?\n[KOH-zah FYE stah-SEH-rah]"),
    ("What are you doing this weekend?\n[What do-thou this end of week?]", "Cosa fai questo fine settimana?\n[KOH-zah FYE KWEHS-toh FEE-neh seht-tee-MAH-nah]"),
    ("Let's meet at six\n[Ourselves we see at-the six]", "Ci vediamo alle sei\n[chee veh-DYAH-moh AHL-leh SAY]"),
    ("Where should we meet?\n[Where ourselves we find?]", "Dove ci troviamo?\n[DOH-veh chee troh-VYAH-moh]"),
    ("Can we reschedule?\n[Can-we move the appointment?]", "Possiamo spostare l'appuntamento?\n[pohs-SYAH-moh spohs-TAH-reh lahp-poon-tah-MEHN-toh]"),
    ("I have to finish this\n[I must finish this]", "Devo finire questo\n[DEH-voh fee-NEE-reh KWEHS-toh]"),
    ("I'm studying for an exam\n[I study for an exam]", "Studio per un esame\n[STOO-dyoh pehr oon eh-ZAH-meh]"),
    ("I need to practice more\n[I have need of to-make more practice]", "Ho bisogno di fare più pratica\n[oh bee-ZOHN-yoh dee FAH-reh pyoo PRAH-tee-kah]"),
    ("How is work going?\n[How goes the work?]", "Come va il lavoro?\n[KOH-meh VAH eel lah-VOH-roh]"),
    ("I'm almost finished\n[I have almost finished]", "Ho quasi finito\n[oh KWAH-zee fee-NEE-toh]"),
    ("Let's start right away\n[We begin immediately]", "Cominciamo subito\n[koh-meen-CHAH-moh SOO-bee-toh]"),
    ("That sounds like a plan\n[It seems a good plan]", "Sembra un buon piano\n[SEHM-brah oon bwon PYAH-noh]"),
    ("I'll be there in ten minutes\n[I arrive in ten minutes]", "Arrivo tra dieci minuti\n[ahr-REE-voh trah DYEH-chee mee-NOO-tee]"),
    ("Are you busy right now?\n[Art-thou busy now?]", "Sei occupato/a adesso?\n[SAY ohk-koo-PAH-toh/tah ah-DEHS-soh]"),
    ("Let's talk about it tomorrow\n[Of-it we speak tomorrow]", "Ne parliamo domani\n[neh pahr-LYAH-moh doh-MAH-nee]"),
    ("I'm off work tomorrow\n[Tomorrow not I work]", "Domani non lavoro\n[doh-MAH-nee nohn lah-VOH-roh]"),

    # --- 17. SOCIALIZING, INVITATIONS & COMPLIMENTS ---
    ("Would you like a coffee?\n[Want-thou a coffee?]", "Vuoi un caffè?\n[vwohy oon kahf-FEH]"),
    ("Let's grab a coffee\n[We take a coffee]", "Prendiamo un caffè\n[prehn-DYAH-moh oon kahf-FEH]"),
    ("Do you want to go out for dinner?\n[Want-thou to-exit to dinner?]", "Vuoi uscire a cena?\n[vwohy oo-SHEE-reh ah CHEH-nah]"),
    ("I'd love to!\n[With pleasure!]", "Con piacere!\n[kohn pyah-CHEH-reh]"),
    ("Maybe another time\n[Maybe an other time]", "Magari un'altra volta\n[mah-GAH-ree oon-AHL-trah VOHL-tah]"),
    ("Thanks for the invitation\n[Thanks for the invitation]", "Grazie per l'invito\n[GRAHT-syeh pehr leen-VEE-toh]"),
    ("It's been a long time!\n[How-much time!]", "Quanto tempo!\n[KWAHN-toh TEHM-poh]"),
    ("How is your family?\n[How stays the your family?]", "Come sta la tua famiglia?\n[KOH-meh STAH lah TOO-ah fah-MEEL-yah]"),
    ("Say hello to your family for me\n[Greet-me the your family]", "Salutami la tua famiglia\n[sah-LOO-tah-mee lah TOO-ah fah-MEEL-yah]"),
    ("This is my friend\n[This is the my friend]", "Questo è il mio amico\n[KWEHS-toh eh eel MEE-oh ah-MEE-koh]"),
    ("You look great!\n[Thou-stay very-well!]", "Stai benissimo!\n[STYE beh-NEES-see-moh]"),
    ("I love your jacket\n[To-me pleases very-much the your jacket]", "Mi piace molto la tua giacca\n[mee PYAH-cheh MOHL-toh lah TOO-ah JAHK-kah]"),
    ("You are very kind\n[Art-thou very kind]", "Sei molto gentile\n[SAY MOHL-toh jehn-TEE-leh]"),
    ("What a beautiful place!\n[What place splendid!]", "Che posto splendido!\n[keh POHS-toh SPLEHN-dee-doh]"),
    ("You're a great cook\n[Thou-cook very-well]", "Cucini benissimo\n[koo-CHEE-nee beh-NEES-see-moh]"),
    ("I had a wonderful time\n[Myself I am amused very-much]", "Mi sono divertito/a molto\n[mee SOH-noh dee-vehr-TEE-toh/tah MOHL-toh]"),
    ("Can I bring anything?\n[Can-I to-bring something?]", "Posso portare qualcosa?\n[POHS-soh pohr-TAH-reh kwahl-KOH-zah]"),
    ("Sit down, please\n[Seat-thyself, for favor]", "Siediti, per favore\n[SYEH-dee-tee, pehr fah-VOH-reh]"),
    ("Make room for me\n[Make-me a little of place]", "Fammi un po' di posto\n[FAHM-mee oon POH dee POHS-toh]"),
    ("Let's celebrate!\n[We celebrate!]", "Festeggiamo!\n[fehs-tehd-JAH-moh]"),
    ("I'm so happy to see you\n[I am so content of to-see-thee]", "Sono così contento/a di vederti\n[SOH-noh koh-ZEE kohn-TEHN-toh/tah dee veh-DEHR-tee]"),
    ("Welcome back!\n[Well returned!]", "Bentornato/a!\n[behn-tohr-NAH-toh/tah]"),
    ("Let's stay a little longer\n[We stay still a little]", "Restiamo ancora un po'\n[rehs-TYAH-moh ahn-KOH-rah oon POH]"),
    ("It's getting late\n[It self makes late]", "Si sta facendo tardi\n[see STAH fah-CHEHN-doh TAHR-dee]"),
    ("I have to get going\n[I must go-away]", "Devo andare via\n[DEH-voh ahn-DAH-reh VEE-ah]"),

    # --- 18. SIGHTSEEING, CULTURE & LEISURE ---
    ("Where is the museum?\n[Where is the museum?]", "Dov'è il museo?\n[doh-VEH eel moo-ZEH-oh]"),
    ("How much is admission?\n[How-much costs the entry?]", "Quanto costa l'ingresso?\n[KWAHN-toh KOHS-tah leen-GREHS-soh]"),
    ("Two adult tickets, please\n[Two tickets adults, for favor]", "Due biglietti adulti, per favore\n[DOO-eh beel-YEHT-tee ah-DOOL-tee, pehr fah-VOH-reh]"),
    ("Is there a guided tour?\n[There is a visit guided?]", "C'è una visita guidata?\n[cheh OO-nah VEE-zee-tah gwee-DAH-tah]"),
    ("Is photography allowed?\n[Can-one to-make photos?]", "Si possono fare foto?\n[see POHS-soh-noh FAH-reh FOH-toh]"),
    ("Let's go for a walk\n[We make a stroll]", "Facciamo una passeggiata\n[faht-CHAH-moh OO-nah pahs-sehd-JAH-tah]"),
    ("What is there to see here?\n[What thing there is to see here?]", "Che cosa c'è da vedere qui?\n[keh KOH-zah cheh dah veh-DEH-reh KWEE]"),
    ("Where is the historic center?\n[Where is the center historic?]", "Dov'è il centro storico?\n[doh-VEH eel CHEHN-troh STOH-ree-koh]"),
    ("What is the local specialty?\n[Which is the specialty local?]", "Qual è la specialità locale?\n[kwahl eh lah speh-chah-lee-TAH loh-KAH-leh]"),
    ("I love Italian food\n[I adore the cuisine Italian]", "Adoro la cucina italiana\n[ah-DOH-roh lah koo-CHEE-nah ee-tahl-YAH-nah]"),
    ("Let's go to the beach\n[We go at-the sea]", "Andiamo al mare\n[ahn-DYAH-moh ahl MAH-reh]"),
    ("Let's go to the mountains\n[We go in mountain]", "Andiamo in montagna\n[ahn-DYAH-moh een mohn-TAHN-yah]"),
    ("What kind of music do you like?\n[What music to-thee pleases?]", "Che musica ti piace?\n[keh MOO-zee-kah tee PYAH-cheh]"),
    ("Have you seen that movie?\n[Hast-thou seen that film?]", "Hai visto quel film?\n[EYE VEES-toh kwehl feelm]"),
    ("I'm reading a good book\n[I stay reading a beautiful book]", "Sto leggendo un bel libro\n[stoh lehd-JEHN-doh oon behl LEE-broh]"),
    ("Do you play any sports?\n[Do-thou some sport?]", "Fai qualche sport?\n[FYE KWAHL-keh spohrt]"),
    ("The view is amazing\n[The view is spectacular]", "La vista è spettacolare\n[lah VEES-tah eh speht-tah-koh-LAH-reh]"),
    ("It's crowded today\n[There is very-much people today]", "C'è molta gente oggi\n[cheh MOHL-tah JEHN-teh OHD-jee]"),
    ("Is it worth visiting?\n[It is-worth the pain to-visit-it?]", "Vale la pena visitarlo?\n[VAH-leh lah PEH-nah vee-zee-TAHR-loh]"),
    ("When does the museum close?\n[At what hour closes the museum?]", "A che ora chiude il museo?\n[ah keh OH-rah KYOO-deh eel moo-ZEH-oh]"),
    ("I want to buy a souvenir\n[I want to-buy a remembrance]", "Voglio comprare un ricordo\n[VOHL-yoh kohm-PRAH-reh oon ree-KOHR-doh]"),
    ("Let's stop for gelato\n[Ourselves we stop for a gelato]", "Ci fermiamo per un gelato\n[chee fehr-MYAH-moh pehr oon jeh-LAH-toh]"),
    ("This city is unforgettable\n[This city is unforgettable]", "Questa città è indimenticabile\n[KWEHS-tah cheet-TAH eh een-dee-mehn-tee-KAH-bee-leh]"),
    ("Where is the nearest café?\n[Where is the bar more near?]", "Dov'è il bar più vicino?\n[doh-VEH eel bahr pyoo vee-CHEE-noh]"),
    ("Let's sit outside\n[Ourselves we sit outside]", "Ci sediamo fuori\n[chee seh-DYAH-moh FWOH-ree]"),

    # --- 19. ASKING FOR FAVORS & POLITE REQUESTS ---
    ("Could you do me a favor?\n[Can-thou to-make-me a favor?]", "Puoi farmi un favore?\n[pwohy FAHR-mee oon fah-VOH-reh]"),
    ("Can you pass me the salt?\n[Can-thou to-pass-me the salt?]", "Puoi passarmi il sale?\n[pwohy pahs-SAHR-mee eel SAH-leh]"),
    ("May I borrow a pen?\n[To-me lend-thou a pen?]", "Mi presti una penna?\n[mee PREHS-tee OO-nah PEHN-nah]"),
    ("Can you hold this for a second?\n[To-me hold-thou this a second?]", "Mi tieni questo un secondo?\n[mee TYEH-nee KWEHS-toh oon seh-KOHN-doh]"),
    ("Could you explain that again?\n[Can-thou to-explain-it of new?]", "Puoi spiegarlo di nuovo?\n[pwohy spyeh-GAHR-loh dee NWOH-voh]"),
    ("Can you show me on the map?\n[To-me it show-You on-the map?]", "Me lo mostra sulla mappa?\n[meh loh MOHS-trah SOOL-lah MAHP-pah]"),
    ("Can you give me a hand?\n[To-me give-thou a hand?]", "Mi dai una mano?\n[mee DYE OO-nah MAH-noh]"),
    ("Could you turn down the volume?\n[Can-thou to-lower the volume?]", "Puoi abbassare il volume?\n[pwohy ahb-bahs-SAH-reh eel voh-LOO-meh]"),
    ("Could you open this for me?\n[To-me open-thou this, for favor?]", "Mi apri questo, per favore?\n[mee AH-pree KWEHS-toh, pehr fah-VOH-reh]"),
    ("May I sit here?\n[Can-I to-sit-myself here?]", "Posso sedermi qui?\n[POHS-soh seh-DEHR-mee KWEE]"),
    ("Do you mind if I open the window?\n[To-thee it displeases if I open the window?]", "Ti dispiace se apro la finestra?\n[tee dees-PYAH-cheh seh AH-proh lah fee-NEHS-trah]"),
    ("Can you wait for me?\n[Me wait-thou?]", "Mi aspetti?\n[mee ahs-PEHT-tee]"),
    ("Could you check this for me?\n[Can-You to-check this?]", "Può controllare questo?\n[pwoh kohn-trohl-LAH-reh KWEHS-toh]"),
    ("Can you send me the link?\n[To-me send-thou the link?]", "Mi mandi il link?\n[mee MAHN-dee eel leenk]"),
    ("Can you write down the address?\n[To-me write-You the address?]", "Mi scrive l'indirizzo?\n[mee SKREE-veh leen-dee-REET-tsoh]"),
    ("Please don't forget\n[For favor not forget-thyself]", "Per favore non dimenticarti\n[pehr fah-VOH-reh nohn dee-mehn-tee-KAHR-tee]"),
    ("Could you tell me where to go?\n[To-me can-You to-say where to-go?]", "Mi può dire dove andare?\n[mee pwoh DEE-reh DOH-veh ahn-DAH-reh]"),
    ("Can I ask you something?\n[Can-I to-ask-thee a thing?]", "Posso chiederti una cosa?\n[POHS-soh KYEH-dehr-tee OO-nah KOH-zah]"),
    ("Save me a seat\n[Keep-me a seat]", "Tienimi un posto\n[TYEH-nee-mee oon POHS-toh]"),
    ("Let me pay this time\n[Leave that I pay this time]", "Lascia che paghi io stavolta\n[LAH-shah keh PAH-gee EE-oh stah-VOHL-tah]"),
    ("Could you call me a taxi?\n[To-me calls-You a taxi?]", "Mi chiama un taxi?\n[mee KYAH-mah oon TAHK-see]"),
    ("Can you take a look?\n[Can-thou to-give a glance?]", "Puoi dare un'occhiata?\n[pwohy DAH-reh oon-ohk-KYAH-tah]"),
    ("Please remind me later\n[Remind-to-me-it more late]", "Ricordamelo più tardi\n[ree-kohr-DAH-meh-loh pyoo TAHR-dee]"),
    ("May I use the bathroom?\n[Can-I to-use the bath?]", "Posso usare il bagno?\n[POHS-soh oo-ZAH-reh eel BAHN-yoh]"),
    ("Give me just a minute\n[Give-me only a minute]", "Dammi solo un minuto\n[DAHM-mee SOH-loh oon mee-NOO-toh]"),

    # --- 20. COMMON EVERYDAY REACTIONS & USEFUL PHRASES ---
    ("I forgot\n[Myself I am forgotten]", "Mi sono dimenticato/a\n[mee SOH-noh dee-mehn-tee-KAH-toh/tah]"),
    ("I remember\n[Myself I remember]", "Mi ricordo\n[mee ree-KOHR-doh]"),
    ("I'm almost there\n[I am almost arrived]", "Sono quasi arrivato/a\n[SOH-noh KWAH-zee ahr-ree-VAH-toh/tah]"),
    ("I'm on my way\n[I stay arriving]", "Sto arrivando\n[stoh ahr-ree-VAHN-doh]"),
    ("Take your time\n[Take-thyself all the time]", "Prenditi tutto il tempo\n[PREHN-dee-tee TOOT-toh eel TEHM-poh]"),
    ("It's worth it\n[It is-worth the pain]", "Ne vale la pena\n[neh VAH-leh lah PEH-nah]"),
    ("It's up to you\n[It depends from thee]", "Dipende da te\n[dee-PEHN-deh dah TEH]"),
    ("That makes total sense\n[It has very-much sense]", "Ha molto senso\n[ah MOHL-toh SEHN-soh]"),
    ("I'm really looking forward to it\n[Not I see the hour of-it]", "Non vedo l'ora davvero\n[nohn VEH-doh LOH-rah dahv-VEH-roh]"),
    ("I miss you\n[To-me thou-lack]", "Mi manchi\n[mee MAHN-kee]"),
    ("Take care of yourself\n[Have care of thee]", "Abbi cura di te\n[AHB-bee KOO-rah dee TEH]"),
    ("What a nice surprise!\n[What beautiful surprise!]", "Che bella sorpresa!\n[keh BEHL-lah sohr-PREH-zah]"),
    ("I'm glad to hear it\n[To-me it makes pleasure to-hear-it]", "Mi fa piacere sentirlo\n[mee FAH pyah-CHEH-reh sehn-TEER-loh]"),
    ("I'm sorry to hear that\n[To-me it displeases very-much]", "Mi dispiace molto\n[mee dees-PYAH-cheh MOHL-toh]"),
    ("Let me check\n[Let-me to-check]", "Fammi controllare\n[FAHM-mee kohn-trohl-LAH-reh]"),
    ("Let me know\n[Make-me to-know]", "Fammi sapere\n[FAHM-mee sah-PEH-reh]"),
    ("I'll call you later\n[Thee I call more late]", "Ti chiamo più tardi\n[tee KYAH-moh pyoo TAHR-dee]"),
    ("See you next time\n[To-the next]", "Alla prossima\n[AHL-lah PROHS-see-mah]"),
    ("Nothing special\n[Nothing of special]", "Niente di speciale\n[NYEHN-teh dee speh-CHAH-leh]"),
    ("Everything will be fine\n[All will-go well]", "Andrà tutto bene\n[ahn-DRAH TOOT-toh BEH-neh]"),
]

italian_set = dict(ITALIAN_PHRASES)

PRESENT_TENSE_CONJUGATIONS = {
    "andare (to go)": [
        ("I go", "io vado"),
        ("you go (singular)", "tu vai"),
        ("he/she goes", "lui/lei va"),
        ("we go", "noi andiamo"),
        ("you go (plural)", "voi andate"),
        ("they go", "loro vanno"),
    ],
    "avere (to have)": [
        ("I have", "io ho"),
        ("you have (singular)", "tu hai"),
        ("he/she has", "lui/lei ha"),
        ("we have", "noi abbiamo"),
        ("you have (plural)", "voi avete"),
        ("they have", "loro hanno"),
    ],
    "capire (to understand)": [
        ("I understand", "io capisco"),
        ("you understand (singular)", "tu capisci"),
        ("he/she understands", "lui/lei capisce"),
        ("we understand", "noi capiamo"),
        ("you understand (plural)", "voi capite"),
        ("they understand", "loro capiscono"),
    ],
    "dire (to say)": [
        ("I say", "io dico"),
        ("you say (singular)", "tu dici"),
        ("he/she says", "lui/lei dice"),
        ("we say", "noi diciamo"),
        ("you say (plural)", "voi dite"),
        ("they say", "loro dicono"),
    ],
    "dovere (to have to)": [
        ("I have to", "io devo"),
        ("you have to (singular)", "tu devi"),
        ("he/she has to", "lui/lei deve"),
        ("we have to", "noi dobbiamo"),
        ("you have to (plural)", "voi dovete"),
        ("they have to", "loro devono"),
    ],
    "essere (to be)": [
        ("I am", "io sono"),
        ("you are (singular)", "tu sei"),
        ("he/she is", "lui/lei è"),
        ("we are", "noi siamo"),
        ("you are (plural)", "voi siete"),
        ("they are", "loro sono"),
    ],
    "fare (to do/make)": [
        ("I do/make", "io faccio"),
        ("you do/make (singular)", "tu fai"),
        ("he/she does/makes", "lui/lei fa"),
        ("we do/make", "noi facciamo"),
        ("you do/make (plural)", "voi fate"),
        ("they do/make", "loro fanno"),
    ],
    "finire (to finish)": [
        ("I finish", "io finisco"),
        ("you finish (singular)", "tu finisci"),
        ("he/she finishes", "lui/lei finisce"),
        ("we finish", "noi finiamo"),
        ("you finish (plural)", "voi finite"),
        ("they finish", "loro finiscono"),
    ],
    "parlare (to speak)": [
        ("I speak", "io parlo"),
        ("you speak (singular)", "tu parli"),
        ("he/she speaks", "lui/lei parla"),
        ("we speak", "noi parliamo"),
        ("you speak (plural)", "voi parlate"),
        ("they speak", "loro parlano"),
    ],
    "potere (can/to be able to)": [
        ("I can", "io posso"),
        ("you can (singular)", "tu puoi"),
        ("he/she can", "lui/lei può"),
        ("we can", "noi possiamo"),
        ("you can (plural)", "voi potete"),
        ("they can", "loro possono"),
    ],
    "prendere (to take)": [
        ("I take", "io prendo"),
        ("you take (singular)", "tu prendi"),
        ("he/she takes", "lui/lei prende"),
        ("we take", "noi prendiamo"),
        ("you take (plural)", "voi prendete"),
        ("they take", "loro prendono"),
    ],
    "sapere (to know)": [
        ("I know", "io so"),
        ("you know (singular)", "tu sai"),
        ("he/she knows", "lui/lei sa"),
        ("we know", "noi sappiamo"),
        ("you know (plural)", "voi sapete"),
        ("they know", "loro sanno"),
    ],
    "stare (to stay/be)": [
        ("I stay/am", "io sto"),
        ("you stay/are (singular)", "tu stai"),
        ("he/she stays/is", "lui/lei sta"),
        ("we stay/are", "noi stiamo"),
        ("you stay/are (plural)", "voi state"),
        ("they stay/are", "loro stanno"),
    ],
    "vedere (to see)": [
        ("I see", "io vedo"),
        ("you see (singular)", "tu vedi"),
        ("he/she sees", "lui/lei vede"),
        ("we see", "noi vediamo"),
        ("you see (plural)", "voi vedete"),
        ("they see", "loro vedono"),
    ],
    "venire (to come)": [
        ("I come", "io vengo"),
        ("you come (singular)", "tu vieni"),
        ("he/she comes", "lui/lei viene"),
        ("we come", "noi veniamo"),
        ("you come (plural)", "voi venite"),
        ("they come", "loro vengono"),
    ],
    "vivere (to live)": [
        ("I live", "io vivo"),
        ("you live (singular)", "tu vivi"),
        ("he/she lives", "lui/lei vive"),
        ("we live", "noi viviamo"),
        ("you live (plural)", "voi vivete"),
        ("they live", "loro vivono"),
    ],
    "volere (to want)": [
        ("I want", "io voglio"),
        ("you want (singular)", "tu vuoi"),
        ("he/she wants", "lui/lei vuole"),
        ("we want", "noi vogliamo"),
        ("you want (plural)", "voi volete"),
        ("they want", "loro vogliono"),
    ],
}


@st.cache_data
def load_vocabulary():
    csv_path = Path(__file__).parent / "1000 Words.csv"
    return pd.read_csv(csv_path)


def play_audio(text):
    """Triggers browser native text-to-speech for the Italian phrase."""
    clean_text = text.split("\n")[0].replace("'", "\\'").replace('"', '\\"')
    js_speech = f"""
    <script>
    if ('speechSynthesis' in window) {{
        window.speechSynthesis.cancel();
        var msg = new SpeechSynthesisUtterance("{clean_text}");
        msg.lang = 'it-IT';
        msg.rate = 0.9;
        window.speechSynthesis.speak(msg);
    }}
    </script>
    """
    st.components.v1.html(js_speech, height=0, width=0)

def normalize_phrase(text: str) -> str:
    """Normalize punctuation, smart apostrophes, casing, and whitespace for answer checks."""
    cleaned = text.replace("\u2019", "'")
    cleaned = re.sub(r"[^\w\s']", "", cleaned).lower()
    return " ".join(cleaned.split())


def extract_english_target(eng_text: str, ita_clean: str) -> str:
    """Return a clean English phrase suitable for word-block unscrambling."""
    eng_line = eng_text.split("\n")[0].strip()
    eng_line = re.sub(r"\s*\([^)]*\)", "", eng_line).strip()
    if " / " in eng_line and " / " not in ita_clean:
        eng_line = eng_line.split(" / ")[0].strip()
    eng_line = re.sub(r"\s+([?!.,])", r"\1", eng_line)
    return eng_line


def extract_literal_target(eng_text: str, ita_clean: str) -> str | None:
    """Return the bracketed literal translation suitable for unscrambling, if present."""
    lines = [line.strip() for line in eng_text.split("\n") if line.strip()]
    if len(lines) < 2:
        return None
    lit = lines[1].strip()
    if lit.startswith("[") and lit.endswith("]"):
        lit = lit[1:-1].strip()
    if lit.startswith("(") and lit.endswith(")"):
        return None
    if " / " in lit and " / " not in ita_clean:
        lit = lit.split(" / ")[0].strip()
    lit = re.sub(r"\s+([?!.,])", r"\1", lit)
    return lit if lit and normalize_phrase(lit) else None


def build_combined_target_words(eng_target: str, lit_target: str | None) -> list[str]:
    """Combine English and literal words as a multiset union so either answer can be built."""
    eng_words = eng_target.split()
    lit_words = lit_target.split() if lit_target else []

    def token_key(word: str) -> str:
        normalized = normalize_phrase(word)
        return normalized if normalized else word

    eng_counts = Counter(token_key(w) for w in eng_words)
    lit_counts = Counter(token_key(w) for w in lit_words)

    eng_tokens: dict[str, list[str]] = {}
    for word in eng_words:
        eng_tokens.setdefault(token_key(word), []).append(word)

    lit_tokens: dict[str, list[str]] = {}
    for word in lit_words:
        lit_tokens.setdefault(token_key(word), []).append(word)

    seen_keys: list[str] = []
    for word in eng_words + lit_words:
        key = token_key(word)
        if key not in seen_keys:
            seen_keys.append(key)

    combined: list[str] = []
    for key in seen_keys:
        needed = max(eng_counts[key], lit_counts[key])
        e_list = eng_tokens.get(key, [])
        l_list = lit_tokens.get(key, [])
        for idx in range(needed):
            if idx < len(e_list) and idx < len(l_list):
                ew, lw = e_list[idx], l_list[idx]
                combined.append(lw if len(lw) < len(ew) else ew)
            elif idx < len(e_list):
                combined.append(e_list[idx])
            else:
                combined.append(l_list[idx])
    return combined


def get_distractors(target_words, num_distractors=3):
    """Gathers realistic distractor words from other Italian phrases."""
    all_italian_words = set()
    for _, ita in ITALIAN_PHRASES:
        clean_ita = ita.split("\n")[0].strip()
        words = clean_ita.split()
        for w in words:
            # Strip punctuation for clean words
            clean_w = re.sub(r'[^\w\s\']', '', w)
            if clean_w and clean_w.lower() not in [t.lower() for t in target_words]:
                all_italian_words.add(clean_w)
    
    return random.sample(list(all_italian_words), min(num_distractors, len(all_italian_words)))


def get_english_distractors(target_words: list[str], num_distractors: int = 3) -> list[str]:
    """Gather realistic distractor words from other English phrases."""
    target_normalized = {normalize_phrase(t) for t in target_words if normalize_phrase(t)}
    all_english_words = set()
    for eng, ita in ITALIAN_PHRASES:
        ita_clean = ita.split("\n")[0].strip()
        eng_target = extract_english_target(eng, ita_clean)
        for word in eng_target.split():
            clean_w = re.sub(r"[^\w\s']", "", word.replace("\u2019", "'"))
            if clean_w and clean_w.lower() not in target_normalized:
                all_english_words.add(clean_w)

    return random.sample(
        list(all_english_words), min(num_distractors, len(all_english_words))
    )

def app():
    # --- Custom CSS Styling ---
    st.markdown("""
    <style>
    .big-font { font-size: 18px !important; text-align: center; }
    .stButton button { height: auto !important; min-height: 50px; width: 100%; font-size: 15px; white-space: pre-wrap !important; word-wrap: break-word; padding: 0.4rem 0.5rem !important; line-height: 1.25 !important; }
    .stButton button div p { white-space: pre-wrap !important; line-height: 1.25 !important; }
    .team-current { font-weight: 700; color: green; }
    .score-label { font-size: 24px; font-weight: bold; text-align: center; }
    .row-space { margin-top: 8px; }
    .card-selected { border: 3px solid yellow !important; }
    .card-matched { opacity: 0.5; }
    
    /* Custom Box Styles */
    .flashcard-box, .unscramble-box {
        background-color: #f8f9fa;
        border: 2px solid #007BFF;
        border-radius: 12px;
        padding: 25px;
        text-align: center;
        margin: 15px 0;
        box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.05);
    }
    .flashcard-title { font-size: 20px; font-weight: bold; color: #1e293b; margin-bottom: 10px; }
    .flashcard-sub { font-size: 18px; color: #475569; white-space: pre-line; }
    .flashcard-answer { font-size: 22px; font-weight: bold; color: #16a34a; margin-top: 15px; border-top: 1px dashed #cbd5e1; padding-top: 15px; white-space: pre-line; }
    .assembled-box { background-color: #e2e8f0; border-radius: 8px; padding: 12px; font-size: 20px; font-weight: bold; color: #0f172a; min-height: 50px; margin-top: 10px; }
    </style>
    """, unsafe_allow_html=True)

    # --- Sidebar Controls ---
    st.sidebar.header("🕹️ Choose Game Mode")
    game_mode = st.sidebar.radio(
        "Select Mode:",
        [
            "🧩 Matching Game",
            "🎴 Flashcards",
            "🧱 Sentence Unscramble (EN ➔ IT)",
            "🔄 Sentence Unscramble (IT ➔ EN)",
            "📚 Vocabulary Matching",
        ],
        key="game_mode",
    )

    # ==========================================
    # --- GAME MODE 1: SENTENCE UNSCRAMBLE (EN -> IT) ---
    # ==========================================
    if game_mode == "🧱 Sentence Unscramble (EN ➔ IT)":
        st.title("🧱 Italian Sentence Builder")
        st.caption("Click word blocks in the correct order to form the Italian sentence! Watch out for distractor words!")

        # Initialize Unscramble State
        if "scramble_idx" not in st.session_state:
            st.session_state.scramble_idx = random.randint(0, len(ITALIAN_PHRASES) - 1)
            st.session_state.selected_words = []
            st.session_state.scramble_checked = False

        def load_new_sentence():
            st.session_state.scramble_idx = random.randint(0, len(ITALIAN_PHRASES) - 1)
            st.session_state.selected_words = []
            st.session_state.scramble_checked = False
            if "scrambled_words" in st.session_state:
                del st.session_state["scrambled_words"]

        eng_text, ita_full = ITALIAN_PHRASES[st.session_state.scramble_idx]
        ita_clean = ita_full.split("\n")[0].strip()

        words_original = ita_clean.split()

        # Scramble correct words + add distractors
        if "scrambled_words" not in st.session_state:
            distractors = get_distractors(words_original, num_distractors=random.randint(2, 3))
            words_copy = list(words_original) + distractors
            random.shuffle(words_copy)
            st.session_state.scrambled_words = words_copy

        # Render Prompt Box
        st.markdown(f"""
        <div class="unscramble-box">
            <div class="flashcard-title">Translate into Italian:</div>
            <div class="flashcard-sub">{eng_text}</div>
            <div class="assembled-box">
                {' '.join(st.session_state.selected_words) if st.session_state.selected_words else '<span style="color:#94a3b8; font-weight:normal;">(Click words below to build phrase)</span>'}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Render Clickable Word Blocks
        st.subheader("Available Words (Includes Distractors):")
        cols = st.columns(min(len(st.session_state.scrambled_words), 6))
        for idx, word in enumerate(st.session_state.scrambled_words):
            col_idx = idx % len(cols)
            is_used = st.session_state.selected_words.count(word) >= st.session_state.scrambled_words.count(word)
            with cols[col_idx]:
                if st.button(word, key=f"word-{idx}", disabled=is_used):
                    st.session_state.selected_words.append(word)
                    st.rerun()

        st.markdown("---")
        b_col1, b_col2, b_col3 = st.columns(3)

        with b_col1:
            if st.button("🧹 Clear Selection"):
                st.session_state.selected_words = []
                st.session_state.scramble_checked = False
                st.rerun()

        with b_col2:
            if st.button("✅ Check Answer"):
                st.session_state.scramble_checked = True
                user_sentence = " ".join(st.session_state.selected_words)
                
                clean_target = re.sub(r'[^\w\s\']', '', ita_clean).lower()
                clean_user = re.sub(r'[^\w\s\']', '', user_sentence).lower()

                if clean_user == clean_target:
                    st.success("🎉 Correct! Excellent job!")
                    play_audio(ita_clean)
                else:
                    st.error(f"❌ Not quite. Correct Italian: **{ita_clean}**")

        with b_col3:
            if st.button("➡️ Next Sentence"):
                load_new_sentence()
                st.rerun()

    # ==========================================
    # --- GAME MODE 2: SENTENCE UNSCRAMBLE (IT -> EN) ---
    # ==========================================
    elif game_mode == "🔄 Sentence Unscramble (IT ➔ EN)":
        st.title("🔄 English sentence builder")
        st.caption(
            "Click word blocks in the correct order to build either the English interpretation "
            "or the literal translation of the Italian phrase. Watch out for distractor words!"
        )

        show_phonetics = st.sidebar.toggle(
            "Show phonetic pronunciation",
            value=True,
            key="it_en_show_phonetics",
        )

        # Initialize Italian -> English unscramble state
        if "it_en_scramble_idx" not in st.session_state:
            st.session_state.it_en_scramble_idx = random.randrange(len(ITALIAN_PHRASES))
            st.session_state.it_en_selected_indices = []
            st.session_state.it_en_result = None

        def load_new_it_en_sentence():
            current_idx = st.session_state.get("it_en_scramble_idx")
            new_idx = random.randrange(len(ITALIAN_PHRASES))
            if len(ITALIAN_PHRASES) > 1 and new_idx == current_idx:
                new_idx = (new_idx + 1) % len(ITALIAN_PHRASES)
            st.session_state.it_en_scramble_idx = new_idx
            st.session_state.it_en_selected_indices = []
            st.session_state.it_en_result = None
            st.session_state.pop("it_en_scrambled_words", None)

        def select_it_en_word(word_idx: int):
            if word_idx not in st.session_state.it_en_selected_indices:
                st.session_state.it_en_selected_indices.append(word_idx)
                st.session_state.it_en_result = None

        def undo_it_en_word():
            if st.session_state.it_en_selected_indices:
                st.session_state.it_en_selected_indices.pop()
                st.session_state.it_en_result = None

        def clear_it_en_selection():
            st.session_state.it_en_selected_indices = []
            st.session_state.it_en_result = None

        eng_text, ita_full = ITALIAN_PHRASES[st.session_state.it_en_scramble_idx]
        ita_clean = ita_full.split("\n")[0].strip()
        eng_target = extract_english_target(eng_text, ita_clean)
        lit_target = extract_literal_target(eng_text, ita_clean)
        has_distinct_literal = (
            lit_target is not None
            and normalize_phrase(lit_target) != normalize_phrase(eng_target)
        )
        words_original = build_combined_target_words(eng_target, lit_target)

        if (
            "it_en_scrambled_words" not in st.session_state
            or st.session_state.get("it_en_pool_mode") != "english_or_literal"
        ):
            distractors = get_english_distractors(
                words_original, num_distractors=random.randint(2, 3)
            )
            words_copy = list(words_original) + distractors
            random.shuffle(words_copy)
            st.session_state.it_en_scrambled_words = words_copy
            st.session_state.it_en_selected_indices = []
            st.session_state.it_en_result = None
            st.session_state.it_en_pool_mode = "english_or_literal"

        selected_words = [
            st.session_state.it_en_scrambled_words[i]
            for i in st.session_state.it_en_selected_indices
        ]

        prompt_italian = ita_full if show_phonetics else ita_clean
        assembled_html = (
            html.escape(" ".join(selected_words))
            if selected_words
            else '<span style="color:#94a3b8; font-weight:normal;">(Click words below to build the English or literal translation)</span>'
        )

        st.markdown(
            f"""
        <div class="unscramble-box">
            <div class="flashcard-title">Translate into English (interpretation or literal):</div>
            <div class="flashcard-sub">{html.escape(prompt_italian)}</div>
            <div class="assembled-box">
                {assembled_html}
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.subheader("Available words (English, literal, and distractors)")
        scrambled_words = st.session_state.it_en_scrambled_words
        cols = st.columns(min(len(scrambled_words), 6))
        for idx, word in enumerate(scrambled_words):
            col_idx = idx % len(cols)
            is_used = idx in st.session_state.it_en_selected_indices
            with cols[col_idx]:
                st.button(
                    word,
                    key=f"it_en_word_{idx}",
                    disabled=is_used,
                    width="stretch",
                    on_click=select_it_en_word,
                    args=(idx,),
                )

        st.markdown("---")
        b_col1, b_col2, b_col3, b_col4, b_col5 = st.columns(5)

        with b_col1:
            if st.button(
                "Play Italian audio",
                icon=":material/volume_up:",
                key="it_en_audio",
                width="stretch",
            ):
                play_audio(ita_clean)

        with b_col2:
            st.button(
                "Undo last",
                icon=":material/undo:",
                key="it_en_undo",
                disabled=not selected_words,
                width="stretch",
                on_click=undo_it_en_word,
            )

        with b_col3:
            st.button(
                "Clear selection",
                icon=":material/backspace:",
                key="it_en_clear",
                disabled=not selected_words,
                width="stretch",
                on_click=clear_it_en_selection,
            )

        with b_col4:
            if st.button(
                "Check answer",
                icon=":material/check_circle:",
                key="it_en_check",
                type="primary",
                disabled=not selected_words,
                width="stretch",
            ):
                user_normalized = normalize_phrase(" ".join(selected_words))
                matches_eng = user_normalized == normalize_phrase(eng_target)
                matches_lit = (
                    lit_target is not None
                    and user_normalized == normalize_phrase(lit_target)
                )
                if matches_eng and matches_lit:
                    st.session_state.it_en_result = "correct_both"
                elif matches_eng:
                    st.session_state.it_en_result = "correct_english"
                elif matches_lit:
                    st.session_state.it_en_result = "correct_literal"
                else:
                    st.session_state.it_en_result = "incorrect"

        with b_col5:
            st.button(
                "Next sentence",
                icon=":material/arrow_forward:",
                key="it_en_next",
                width="stretch",
                on_click=load_new_it_en_sentence,
            )

        eng_lines = [line.strip() for line in eng_text.split("\n") if line.strip()]
        full_eng_note = " — ".join(eng_lines)
        result = st.session_state.it_en_result
        if result == "correct_both":
            st.success(f"Correct! **{full_eng_note}**", icon=":material/celebration:")
        elif result == "correct_english":
            st.success(
                f"Correct (English interpretation)! **{full_eng_note}**",
                icon=":material/celebration:",
            )
        elif result == "correct_literal":
            st.success(
                f"Correct (literal translation)! **{full_eng_note}**",
                icon=":material/celebration:",
            )
        elif result == "incorrect":
            accepted = f"English: **{eng_target}**"
            if has_distinct_literal:
                accepted += f"  |  Literal: **{lit_target}**"
            st.error(
                f"Not quite. Accepted answers — {accepted}",
                icon=":material/error:",
            )

    # ==========================================
    # --- GAME MODE 3: FLASHCARDS ---
    # ==========================================
    elif game_mode == "🎴 Flashcards":
        st.title("🎴 Italian Flashcards")
        st.caption("Press **Spacebar** or **Enter** to flip the card, then press again for the next phrase!")

        card_dir = st.sidebar.radio("Prompt Direction:", ["English ➔ Italian", "Italian ➔ English"])

        if "fc_index" not in st.session_state:
            st.session_state.fc_index = random.randint(0, len(ITALIAN_PHRASES) - 1)
            st.session_state.fc_show_answer = False

        def next_card():
            st.session_state.fc_index = random.randint(0, len(ITALIAN_PHRASES) - 1)
            st.session_state.fc_show_answer = False

        def toggle_answer():
            st.session_state.fc_show_answer = not st.session_state.fc_show_answer
            curr_eng, curr_ita = ITALIAN_PHRASES[st.session_state.fc_index]
            if st.session_state.fc_show_answer:
                play_audio(curr_ita)

        curr_eng, curr_ita = ITALIAN_PHRASES[st.session_state.fc_index]

        if card_dir == "English ➔ Italian":
            prompt_text = curr_eng
            answer_text = curr_ita
        else:
            prompt_text = curr_ita
            answer_text = curr_eng

        st.markdown(f"""
        <div class="flashcard-box">
            <div class="flashcard-title">Card #{st.session_state.fc_index + 1} of {len(ITALIAN_PHRASES)}</div>
            <div class="flashcard-sub">{prompt_text}</div>
            {f'<div class="flashcard-answer">{answer_text}</div>' if st.session_state.fc_show_answer else ''}
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if not st.session_state.fc_show_answer:
                if st.button("👁️ Show Answer (Spacebar)", key="fc_btn_flip"):
                    toggle_answer()
                    st.rerun()
            else:
                if st.button("➡️ Next Random Card (Spacebar)", key="fc_btn_next"):
                    next_card()
                    st.rerun()

        with col2:
            if st.button("🔊 Replay Italian Audio"):
                play_audio(curr_ita)

    # ==========================================
    # --- GAME MODE 3: MATCHING GAME ---
    # ==========================================
    elif game_mode == "🧩 Matching Game":
        st.sidebar.header("🎮 Game Setup")
        num_pairs = st.sidebar.slider("Number of word pairs:", 10, len(italian_set), 30, step=1)
        num_teams = st.sidebar.slider("Number of teams:", 2, 4, 4, step=1)

        if "initialized" not in st.session_state:
            st.session_state.initialized = False
            st.session_state.num_teams = num_teams
        
        if st.session_state.initialized:
            num_teams = st.session_state.num_teams
        
        team_colors = ["#FF4B4B", "#007BFF", "#2ECC71", "#F4B400"][:num_teams]

        if st.sidebar.button("🔁 Start New Game") or not st.session_state.initialized:
            st.session_state.num_teams = num_teams
            selected = random.sample(list(italian_set.items()), num_pairs)
            pairs = []
            for eng, ita in selected:
                pairs.append((eng, "eng"))
                pairs.append((ita, "ita"))
            random.shuffle(pairs)

            st.session_state.cards = pairs
            st.session_state.selected = []
            st.session_state.matched = []
            st.session_state.matched_by_team = {}
            st.session_state.matched_history = []
            st.session_state.turns = 0
            st.session_state.team_scores = [0] * num_teams
            st.session_state.current_team = random.randint(0, num_teams - 1)
            st.session_state.audio_to_play = None
            st.session_state.initialized = True
            st.rerun()

        def is_matching_pair(idx1, idx2):
            card1, type1 = st.session_state.cards[idx1]
            card2, type2 = st.session_state.cards[idx2]
            if type1 == type2:
                return False
            if type1 == "eng":
                return italian_set[card1] == card2
            else:
                return italian_set[card2] == card1

        def flip_card(index):
            if index in st.session_state.matched or index in st.session_state.selected:
                return

            st.session_state.selected.append(index)

            if len(st.session_state.selected) == 2:
                idx1, idx2 = st.session_state.selected
                st.session_state.turns += 1
                if is_matching_pair(idx1, idx2):
                    st.session_state.matched.extend([idx1, idx2])
                    team = st.session_state.current_team
                    st.session_state.matched_by_team[idx1] = team
                    st.session_state.matched_by_team[idx2] = team
                    st.session_state.team_scores[team] += 1
                    
                    c1_text, c1_type = st.session_state.cards[idx1]
                    c2_text, c2_type = st.session_state.cards[idx2]
                    eng_phrase = c1_text if c1_type == "eng" else c2_text
                    ita_phrase = c2_text if c1_type == "eng" else c1_text
                    
                    st.session_state.audio_to_play = ita_phrase
                    st.session_state.matched_history.append((eng_phrase, ita_phrase, team))
                    st.session_state.selected = []
                else:
                    st.session_state.selected = []
                    st.session_state.audio_to_play = None
                    st.session_state.current_team = (st.session_state.current_team + 1) % len(st.session_state.team_scores)

        if st.sidebar.button("🔀 Switch Team"):
            st.session_state.selected = []
            st.session_state.audio_to_play = None
            st.session_state.current_team = (st.session_state.current_team + 1) % len(st.session_state.team_scores)

        if st.session_state.get("audio_to_play"):
            play_audio(st.session_state.audio_to_play)
            st.session_state.audio_to_play = None

        st.markdown(f"### Current turn: Team {st.session_state.current_team + 1}")
        cols_per_row = 6
        num_cards = len(st.session_state.cards)

        for start in range(0, num_cards, cols_per_row):
            cols = st.columns(cols_per_row)
            for i, col in enumerate(cols):
                idx = start + i
                if idx >= num_cards:
                    continue
                card, ctype = st.session_state.cards[idx]
                
                clean_card = card.replace("<br>", "\n").replace(" <br>", "\n")

                with col:
                    if idx in st.session_state.matched:
                        team = st.session_state.matched_by_team.get(idx, 0)
                        color = team_colors[team]
                        html_formatted = clean_card.replace("\n", "<br>")
                        st.markdown(f"<div class='big-font card-matched' style='color:{color}'>{html_formatted}</div>", unsafe_allow_html=True)
                    else:
                        if st.button(clean_card, key=f"card-{idx}"):
                            flip_card(idx)
            st.markdown("<div class='row-space'></div>", unsafe_allow_html=True)

        st.markdown("---")
        score_cols = st.columns(len(st.session_state.team_scores))
        for t in range(len(st.session_state.team_scores)):
            color = team_colors[t]
            label = f"Team {t+1}: {st.session_state.team_scores[t]}"
            if t == st.session_state.current_team:
                score_cols[t].markdown(f"<div class='score-label team-current' style='color:{color}'>{label} ⬅️</div>", unsafe_allow_html=True)
            else:
                score_cols[t].markdown(f"<div class='score-label' style='color:{color}'>{label}</div>", unsafe_allow_html=True)

        st.markdown(f"**Turns taken:** {st.session_state.turns}")

        st.markdown("---")
        st.subheader("📝 Matched Pairs History (In Order)")
        
        if len(st.session_state.matched_history) == 0:
            st.caption("No pairs matched yet. Flip cards to make a match!")
        else:
            for idx, (eng, ita, team_idx) in enumerate(st.session_state.matched_history, 1):
                t_color = team_colors[team_idx]
                formatted_eng = eng.replace("\n", " ").replace("<br>", " ")
                formatted_ita = ita.replace("\n", " ").replace("<br>", " ")
                st.markdown(
                    f"**{idx}.** {formatted_eng} ↔️ **{formatted_ita}** "
                    f"<span style='color:{t_color}; font-weight:bold;'>(Matched by Team {team_idx + 1})</span>",
                    unsafe_allow_html=True
                )

        if len(st.session_state.matched) == len(st.session_state.cards):
            st.success("🎉 Game Over! All pairs matched!")
            winner = max(range(len(st.session_state.team_scores)), key=lambda i: st.session_state.team_scores[i])
            st.info(f"🏆 Winner: Team {winner + 1} with {st.session_state.team_scores[winner]} points!")

        if st.button("🔁 Restart Game"):
            st.session_state.clear()
            st.rerun()

    else:
        st.title("📚 Italian Vocabulary Matching")
        st.caption(
            "Match Italian vocabulary with its English meaning, or practice all six "
            "present-tense forms of a verb."
        )

        vocabulary_deck = st.sidebar.radio(
            "Vocabulary set:",
            ["Word list", "Verb conjugations"],
            key="vocabulary_deck",
        )

        if vocabulary_deck == "Word list":
            vocabulary = load_vocabulary()
            part_options = ["All"] + sorted(
                vocabulary["Part"].dropna().astype(str).unique().tolist()
            )
            vocabulary_part = st.sidebar.selectbox(
                "Part of speech:", part_options, key="vocabulary_part"
            )
            if vocabulary_part != "All":
                vocabulary = vocabulary[vocabulary["Part"] == vocabulary_part]

            vocabulary = vocabulary.dropna(subset=["Italiano", "English"]).copy()
            vocabulary["Italiano"] = vocabulary["Italiano"].astype(str).str.strip()
            vocabulary["English"] = vocabulary["English"].astype(str).str.strip()
            vocabulary = vocabulary[
                vocabulary["Italiano"].ne("") & vocabulary["English"].ne("")
            ].drop_duplicates(subset=["Italiano", "English"])
            vocabulary = vocabulary[
                ~vocabulary.duplicated("Italiano", keep=False)
                & ~vocabulary.duplicated("English", keep=False)
            ]
            available_pairs = list(
                vocabulary[["English", "Italiano"]].itertuples(index=False, name=None)
            )
            if len(available_pairs) < 6:
                st.info(
                    "There are not enough unambiguous word pairs in this category. "
                    "Choose another part of speech."
                )
                return

            num_pairs = st.sidebar.slider(
                "Pairs in this round:",
                min_value=6,
                max_value=min(30, len(available_pairs)),
                value=min(12, len(available_pairs)),
                key="vocabulary_pair_count",
            )
            selected_verb = None
            st.caption(f"{len(available_pairs)} unambiguous word pairs available.")
        else:
            selected_verb = st.sidebar.selectbox(
                "Verb:",
                list(PRESENT_TENSE_CONJUGATIONS),
                key="vocabulary_verb",
            )
            vocabulary_part = None
            available_pairs = PRESENT_TENSE_CONJUGATIONS[selected_verb]
            num_pairs = len(available_pairs)
            st.caption(
                "Each round includes io, tu, lui/lei, noi, voi, and loro in the "
                "present tense."
            )

        num_teams = st.sidebar.slider(
            "Number of teams:", min_value=2, max_value=4, value=2, key="vocabulary_teams"
        )
        start_new_game = st.sidebar.button(
            "Start new round", key="vocabulary_start_game"
        )
        round_config = (
            vocabulary_deck,
            vocabulary_part,
            selected_verb,
            num_pairs,
            num_teams,
        )

        if (
            start_new_game
            or not st.session_state.get("vocabulary_initialized", False)
            or st.session_state.get("vocabulary_round_config") != round_config
        ):
            if vocabulary_deck == "Word list":
                selected_pairs = random.sample(available_pairs, num_pairs)
            else:
                selected_pairs = list(available_pairs)

            cards = []
            for pair_index, (english, italian) in enumerate(selected_pairs):
                cards.extend(
                    [
                        (english, pair_index, "english"),
                        (italian, pair_index, "italian"),
                    ]
                )
            random.shuffle(cards)

            st.session_state.vocabulary_pairs = selected_pairs
            st.session_state.vocabulary_cards = cards
            st.session_state.vocabulary_selected = []
            st.session_state.vocabulary_matched = []
            st.session_state.vocabulary_history = []
            st.session_state.vocabulary_turns = 0
            st.session_state.vocabulary_scores = [0] * num_teams
            st.session_state.vocabulary_current_team = random.randrange(num_teams)
            st.session_state.vocabulary_round_config = round_config
            st.session_state.vocabulary_initialized = True

        if st.session_state.get("vocabulary_initialized", False):
            if st.sidebar.button("Switch team", key="vocabulary_switch_team"):
                st.session_state.vocabulary_selected = []
                st.session_state.vocabulary_current_team = (
                    st.session_state.vocabulary_current_team + 1
                ) % len(st.session_state.vocabulary_scores)

            st.markdown(
                f"### Current turn: Team "
                f"{st.session_state.vocabulary_current_team + 1}"
            )

            def select_vocabulary_card(card_index):
                if (
                    card_index in st.session_state.vocabulary_matched
                    or card_index in st.session_state.vocabulary_selected
                ):
                    return

                st.session_state.vocabulary_selected.append(card_index)
                if len(st.session_state.vocabulary_selected) != 2:
                    return

                first, second = st.session_state.vocabulary_selected
                first_card = st.session_state.vocabulary_cards[first]
                second_card = st.session_state.vocabulary_cards[second]
                st.session_state.vocabulary_turns += 1

                if first_card[1] == second_card[1] and first_card[2] != second_card[2]:
                    st.session_state.vocabulary_matched.extend([first, second])
                    team = st.session_state.vocabulary_current_team
                    st.session_state.vocabulary_scores[team] += 1
                    english, italian = st.session_state.vocabulary_pairs[first_card[1]]
                    st.session_state.vocabulary_history.append(
                        (english, italian, team)
                    )
                else:
                    st.session_state.vocabulary_current_team = (
                        st.session_state.vocabulary_current_team + 1
                    ) % len(st.session_state.vocabulary_scores)

                st.session_state.vocabulary_selected = []

            cards = st.session_state.vocabulary_cards
            for start in range(0, len(cards), 6):
                columns = st.columns(6)
                for column, card_index in zip(
                    columns, range(start, min(start + 6, len(cards)))
                ):
                    label = cards[card_index][0]
                    with column:
                        if card_index in st.session_state.vocabulary_matched:
                            st.button(
                                f"✓ {label}",
                                key=f"vocabulary_card_{card_index}",
                                disabled=True,
                            )
                        elif card_index in st.session_state.vocabulary_selected:
                            st.button(
                                f"◉ {label}",
                                key=f"vocabulary_card_{card_index}",
                                disabled=True,
                            )
                        else:
                            st.button(
                                label,
                                key=f"vocabulary_card_{card_index}",
                                on_click=select_vocabulary_card,
                                args=(card_index,),
                            )

            score_columns = st.columns(len(st.session_state.vocabulary_scores))
            for team, score in enumerate(st.session_state.vocabulary_scores):
                score_columns[team].metric(f"Team {team + 1}", score)

            st.markdown(f"**Turns taken:** {st.session_state.vocabulary_turns}")
            st.subheader("Matched pairs")
            if st.session_state.vocabulary_history:
                for index, (english, italian, team) in enumerate(
                    st.session_state.vocabulary_history, start=1
                ):
                    st.write(
                        f"{index}. {english} ↔ {italian} "
                        f"(Team {team + 1})"
                    )
            else:
                st.caption("No pairs matched yet.")

            if len(st.session_state.vocabulary_matched) == len(cards):
                st.success("All vocabulary pairs matched!")
                winner = max(
                    range(len(st.session_state.vocabulary_scores)),
                    key=st.session_state.vocabulary_scores.__getitem__,
                )
                st.info(
                    f"Winner: Team {winner + 1} with "
                    f"{st.session_state.vocabulary_scores[winner]} points."
                )

if __name__ == "__main__":
    app()
