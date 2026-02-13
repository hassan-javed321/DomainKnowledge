import { Component } from '@angular/core';
import { LlmService } from '../llm.service';


@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {

  messages = [
    { role: 'assistant', text: 'Hi 👋 I am a Geoscience Assistant.' }
  ];

  userInput = '';
  loading = false;

  constructor(private llmService: LlmService) {}

  sendMessage(): void {
    if (!this.userInput.trim() || this.loading) return;

    const userMessage = this.userInput.trim();

    this.messages.push({ role: 'user', text: userMessage });
    this.userInput = '';
    this.loading = true;

    this.llmService.generate(userMessage).subscribe({
      next: (res) => {
        this.messages.push({
          role: 'assistant',
          text: res.response
        });
        this.loading = false;
      },
      error: () => {
        this.messages.push({
          role: 'assistant',
          text: '⚠️ Server error. Please try again.'
        });
        this.loading = false;
      }
    });
  }
}
