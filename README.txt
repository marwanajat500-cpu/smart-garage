PROJET SMART HOME - CONTROLE PAR NOMBRE DE DOIGTS

1. Ouvre le dossier SmartHome dans Visual Studio Code.
2. Ouvre le terminal de VS Code.
3. Installe les bibliotheques :
   python -m pip install -r requirements.txt
4. Televerse smart_home_arduino.ino avec l'IDE Arduino.
   Le moniteur serie doit etre ferme avant de lancer Python.
   Python utilise COM8 a 9600 bauds; le sketch renvoie un acquittement
   apres chaque commande.
5. Lance le programme :
   python main.py

La webcam s'ouvre en 640x480 (tampon de capture reduit), affiche les
points de la main et indique en temps reel le nombre de doigts leves ainsi
que l'action associee. La communication serie tourne en arriere-plan pour
que l'attente de l'Arduino ne bloque pas l'affichage.

- 0 doigt : commande "0", toutes les LED eteintes
- 1 doigt : commande "1", LED D8 allumee
- 2 doigts : commande "2", LED D9 allumee
- 3 doigts : commande "3", servo D10 a 90 degres
- 4 doigts : commande "4", LED D8 et D9 allumees
- 5 doigts : commande "5", toutes les LED eteintes
- 6 doigts : commande "6", servo D10 a 0 degre

La detection accepte deux mains pour pouvoir compter jusqu'a 10 doigts.
Sans main, la commande "0" eteint les deux LED.
Le projet utilise l'API MediaPipe Tasks, qui n'expose pas l'option
model_complexity de l'ancienne API Hands.

Appuie sur Q pour fermer la fenetre. Le programme envoie "5" pour eteindre
les LED et "6" pour ramener le servo a 0 degre avant de fermer la serie.
Le modele MediaPipe hand_landmarker.task doit rester dans le dossier du projet.

BRANCHEMENTS

- LED D8 : broche D8 -> resistance 220 ohms -> anode LED -> cathode -> GND
- LED D9 : broche D9 -> resistance 220 ohms -> anode LED -> cathode -> GND
- Servo signal : broche D10
- Servo alimentation : 5V Arduino
- Servo masse : GND Arduino

Pour un servo qui consomme beaucoup de courant, utilise une alimentation
externe 5V, relie sa masse a la masse Arduino et conserve le signal sur D10.
