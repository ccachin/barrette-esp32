# test_memoire.py - l'ESP32-C3 n'a pas de PSRAM : un framebuffer RGB565 240x240 (115 200 octets) est impossible ; l'ecran utilise 28 800 octets (4 bits).
import gc
gc.collect()
print("RAM libre au depart :", gc.mem_free(), "octets (il en faut ~115 200 pour l'ecran + de la marge)")
try:
    b = bytearray(240 * 240 * 2)
    print("framebuffer 240x240 : OK, reste", gc.mem_free())
    del b
except MemoryError:
    print("framebuffer 240x240 : IMPOSSIBLE -> il faudra travailler par bandes ou en couleurs reduites")
gc.collect()
try:
    import network
    network.WLAN(network.AP_IF).active(True)
    gc.collect()
    print("avec le Wi-Fi allume, il reste :", gc.mem_free())
    network.WLAN(network.AP_IF).active(False)
except Exception as e:
    print("Wi-Fi :", e)
