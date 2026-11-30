from time import ticks_ms, ticks_diff
from config import (
    BTN_GAUCHE,
    BTN_DROITE,
    BTN_OK,
    PIN_TOUCH,
    ANTI_REBOND_MS
)

class Bouton:
    def __init__(self, pin, actif=0):
        self.pin = pin
        self.actif = actif
        self.dernier_etat = pin.value()
        self.etat_stable = pin.value()
        self.dernier_changement = ticks_ms()

    def appui(self):
        maintenant = ticks_ms()
        etat = self.pin.value()

        # Detecter un changement electrique
        if etat != self.dernier_etat:
            self.dernier_changement = maintenant
            self.dernier_etat = etat

        # Verifier que le signal est stable
        if ticks_diff(maintenant, self.dernier_changement) >= ANTI_REBOND_MS:
            if etat != self.etat_stable:
                self.etat_stable = etat

                # Verifie si l'etat correspond a l'etat actif (0 ou 1)
                if etat == self.actif:
                    return True

        return False

# Creation des boutons
gauche = Bouton(BTN_GAUCHE, actif=0)
droite = Bouton(BTN_DROITE, actif=0)
ok = Bouton(BTN_OK, actif=0)
touch = Bouton(PIN_TOUCH, actif=1)
