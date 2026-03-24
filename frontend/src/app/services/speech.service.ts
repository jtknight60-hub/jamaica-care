import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class SpeechService {
  private synth = window.speechSynthesis;

  speak(text: string) {
    if (!text || this.synth.speaking) return;

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1; // speed (0.5 = slow, 1 = normal, 2 = fast)
    utterance.pitch = 1; // tone
    utterance.volume = 1; // volume

    this.synth.speak(utterance);
  }

  stop() {
    if (this.synth.speaking) {
      this.synth.cancel();
    }
  }
}
