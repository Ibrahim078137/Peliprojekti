# TEE PELI TÄHÄN
import pygame
import random
# Luodaan pelin pohja
class Survival:
    def __init__(self):
        pygame.init()
        self.x = 840
        self.y = 680
        self.naytto = pygame.display.set_mode((self.x, self.y))
        self.aloitus_aika = pygame.time.get_ticks()
        self.fontti = pygame.font.SysFont("Arial", 24)
        pygame.display.set_caption("Survival")

        self.lataa_kuvat()

        self.hahmo = self.kuvat[0]
        self.hirvio = self.kuvat[1]
        self.aloitus_x = self.x / 2 - self.hahmo.get_width() / 2
        self.aloitus_y = self.y - self.hahmo.get_height()

        self.oikealle = False
        self.vasemmalle = False
        self.alas = False
        self.ylos = False

        self.peli_loppui = False
        self.loppu_aika = None

        self.paras_aika = self.lue_paras_aika()

        self.hirviot = []
        self.hirvio_laskuri = random.randint(10, 40)

        self.vaaka_hirviot = []
        self.vaaka_hirvio_laskuri = random.randint(30, 100)

        self.kello = pygame.time.Clock()

        self.silmukka()

    def lue_paras_aika(self):
        try:
            with open("paras_aika.txt") as tiedosto:
                paras = tiedosto.read()
                return int(paras)
        except FileNotFoundError:
            return None

    def tallenna_paras_aika(self):
        with open("paras_aika.txt", "w") as tiedosto:
            tiedosto.write(str(self.paras_aika))

    def lataa_kuvat(self):
        self.kuvat = []
        for nimi in ["robo", "hirvio"]:
            self.kuvat.append(pygame.image.load(nimi + ".png"))

    def kasittele_tapahtumat(self):
        for tapahtuma in pygame.event.get():
            if tapahtuma.type == pygame.QUIT:
                exit()

            if tapahtuma.type == pygame.KEYDOWN:
                if tapahtuma.key == pygame.K_RIGHT:
                    self.oikealle = True
                if tapahtuma.key == pygame.K_LEFT:
                    self.vasemmalle = True
                if tapahtuma.key == pygame.K_DOWN:
                    self.alas = True
                if tapahtuma.key == pygame.K_UP:
                    self.ylos = True

            if tapahtuma.type == pygame.KEYUP:
                if tapahtuma.key == pygame.K_RIGHT:
                    self.oikealle = False
                if tapahtuma.key == pygame.K_LEFT:
                    self.vasemmalle = False
                if tapahtuma.key == pygame.K_DOWN:
                    self.alas = False
                if tapahtuma.key == pygame.K_UP:
                    self.ylos = False

    def liikuta_hahmoa(self):
        leveys = self.hahmo.get_width()
        korkeus = self.hahmo.get_height()

        if self.oikealle and self.aloitus_x <= self.x - leveys:
            self.aloitus_x += 2
        if self.vasemmalle and self.aloitus_x >= 0:
            self.aloitus_x -= 2
        if self.alas and self.aloitus_y <= self.y - korkeus:
            self.aloitus_y += 2
        if self.ylos and self.aloitus_y >= 0:
            self.aloitus_y -= 2

    def hirvio_sade(self):
        self.hirvio_laskuri -= 1
        if self.hirvio_laskuri <= 0:
            x = random.randint(0, self.x - self.hirvio.get_width())
            self.hirviot.append({"x": x, "y": -self.hirvio.get_height(), "nopeus": random.randint(3, 5)})
            self.hirvio_laskuri = random.randint(10, 40)
        # Liikutetaan hirviöt
        for h in self.hirviot:
            h["y"] += h["nopeus"]

        # Poistetaan ne, jotka ovat menneet ruudun alapuolelle
        self.hirviot = [h for h in self.hirviot if h["y"] < self.y]

        self.vaaka_hirvio_laskuri -= 1
        if self.vaaka_hirvio_laskuri <= 0:
            y = random.randint(0, self.y - self.hirvio.get_height())
            self.vaaka_hirviot.append({"x": -self.hirvio.get_width(), "y": y})
            self.vaaka_hirvio_laskuri = random.randint(30, 100)
        # Liikutetaan hirviöt
        for i in self.vaaka_hirviot:
            i["x"] += 3

        # Poistetaan ne, jotka ovat menneet ruudun oikeallepuolelle
        self.vaaka_hirviot = [i for i in self.vaaka_hirviot if i["x"] < self.x]

    def tarkista_tormays(self):
        hahmo = self.hahmo.get_rect(topleft=(self.aloitus_x, self.aloitus_y))
        for h in self.hirviot:
            if hahmo.colliderect(self.hirvio.get_rect(topleft=(h["x"], h["y"]))):
                self.paata_peli()
                return
        for i in self.vaaka_hirviot:
            if hahmo.colliderect(self.hirvio.get_rect(topleft=(i["x"], i["y"]))):
                self.paata_peli()
                return

    def paata_peli(self):
        self.peli_loppui = True
        self.loppu_aika = (pygame.time.get_ticks() - self.aloitus_aika) // 1000 

        # Pidempi aika on parempi
        if self.paras_aika is None or self.loppu_aika > self.paras_aika:
            self.paras_aika = self.loppu_aika
            self.tallenna_paras_aika()

    def piirra_naytto(self):
        self.naytto.fill((255, 255, 255))
        for h in self.hirviot:
            self.naytto.blit(self.hirvio, (h["x"], h["y"]))
        for i in self.vaaka_hirviot:
            self.naytto.blit(self.hirvio, (i["x"], i["y"]))
        self.naytto.blit(self.hahmo, (self.aloitus_x, self.aloitus_y))
        if self.peli_loppui:
            sekunnit = self.loppu_aika
        else:
            sekunnit = (pygame.time.get_ticks() - self.aloitus_aika) // 1000
        aika_teksti = self.fontti.render(f"Aika: {sekunnit} s", True, (0, 0, 0))
        self.naytto.blit(aika_teksti, (0, 0))
        # Paras aika (tallennettu)
        if self.paras_aika is not None:
            parhain_aika = self.fontti.render(f"Paras aika: {self.paras_aika} s", True, (0, 0, 0))
            self.naytto.blit(parhain_aika, (0, 30))
        pygame.display.flip()

    def silmukka(self):
        while True:
            self.kasittele_tapahtumat()
            if not self.peli_loppui:
                self.liikuta_hahmoa()
                self.hirvio_sade()
                self.tarkista_tormays()
            self.piirra_naytto()
            self.kello.tick(60)

if __name__ == "__main__":
    Survival()