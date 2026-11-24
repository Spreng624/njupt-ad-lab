#!/usr/bin/env python3
import os
import subprocess

from scapy.all import ARP, Ether, get_if_hwaddr, sendp, sniff


CANARY_IP = "10.30.50.250"


def main():
    lab_ip = os.environ.get("LAB_IP", "10.30.50.99")
    interface = subprocess.check_output(
        ["sh", "-c", f"ip -o -4 addr show | awk '$4 ~ \"^{lab_ip}/\" {{print $2; exit}}'"],
        text=True,
    ).strip()
    if not interface:
        raise SystemExit(f"interface with {lab_ip} not found")
    my_mac = get_if_hwaddr(interface)
    print(f"promiscuous sniffer simulation on {interface} ({my_mac})", flush=True)

    def answer(packet):
        if ARP not in packet or packet[ARP].op != 1:
            return
        if packet[ARP].pdst != CANARY_IP or packet[ARP].psrc == lab_ip:
            return
        reply = (
            Ether(src=my_mac, dst=packet[Ether].src)
            / ARP(
                op=2,
                hwsrc=my_mac,
                psrc=CANARY_IP,
                hwdst=packet[Ether].src,
                pdst=packet[ARP].psrc,
            )
        )
        sendp(reply, iface=interface, verbose=False)
        print(f"answered canary ARP request as {CANARY_IP}", flush=True)

    sniff(iface=interface, filter="arp", prn=answer, store=False, promisc=True)


if __name__ == "__main__":
    main()

