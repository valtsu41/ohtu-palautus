Agentti teki ihan toimiva verkkokäyttöliittymän. Testasin sen itse, ja selasin koodin läpi.

En joutunut ohjaamaan agenttia juuri yhtään ohjetiedostojen sekä promptauksien lisäksi, se teki asiat ihan tarpeeksi järkevästi niiden avulla.

Mielestäni koodi on ymmärrettävää, mutta se voisi ehkä olla hieman vähemmän "ad hoc" tietyissä kohtaa. Agentti ei muuttanut vanhaa koodiani juuri ollenkaan, ehkä annoin hieman liian voimakkaan ohjeen olla tekemättä logiikkaa uudelleen AGENTS.md -ohjeissa. Se kuitenkin löysi katselmoinnissa arkkitehtuurista paranneltavaa jonka jälkeen ohjeistin sitä korjaamaan sen, jolloin se muutti vanhaa koodiani.

Muutoksen tekeminen oli melko helppoa, piti vain muistaa vaihtaa myös tekstit jotta ne eivät kertoisi enää *viidestä* voitosta.

Agentti noudatti ohjeita. Tämän varmistaminen oli melko helppoa lukemalla sen tuloste. Ja vertaamalla sitä ohjeisiin.

Agentti löysi katselmoinnissa yhden arkkitehtuurihavainnon (voitot tarkistetaan kahdessa paikassa), kaksi testihavaintoa (ydinkomponentteja ja konsolipeliä ei testata, osa robot testeistä etsii vain testijonoja) ja kolme tietoturvahavaintoa (pyynnön dataa ei rajoiteta, pelejä ei poisteta muistista, json-tietorakennetta ei validoida). Mielestäni kaikki ovat ainakin jossain määrin aiheellisisa huomioita, jotka kannattaisi korjata. Korjautin itse arkkitehtuurihavainnon tehtävässä.

Uutena asiana tässä tehtävässä opin tekemään OpenCode-komentoja.