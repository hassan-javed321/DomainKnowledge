import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

interface GenerateRequest {
  prompt: string;
}

interface GenerateResponse {
  prompt: string;
  response: string;
}

@Injectable({
  providedIn: 'root'
})
export class LlmService {

  // 🔧 Change later via environment.ts if needed
  private API_URL = 'http://geoscience_inference:8000/generate';

  constructor(private http: HttpClient) {}

  generate(prompt: string): Observable<GenerateResponse> {
    const payload: GenerateRequest = { prompt };
    return this.http.post<GenerateResponse>(this.API_URL, payload);
  }
}
