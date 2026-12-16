from time import ticks_ms, ticks_diff
from config import (
    ANTI_REBOND_MS,
    BTN_DROITE,
    BTN_GAUCHE,
    BTN_OK,
    PIN_TOUCH,
)
from machine import Pin


class Bouton:

  def __init__(self, pin_num, actif=0):
    # Si actif == 0, le bouton relie la broche a la masse (GND) -> on active PULL_UP
    # Si actif == 1, le signal envoie du 3.3V -> on active PULL_DOWN
    pull = Pin.PULL_UP if actif == 0 else Pin.PULL_DOWN
    self.pin = Pin(pin_num, Pin.IN, pull)

    self.actif = actif
    self.dernier_etat = self.pin.value()
    self.etat_stable = self.pin.value()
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
