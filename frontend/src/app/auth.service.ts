import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, BehaviorSubject, throwError } from 'rxjs';
import { tap, catchError } from 'rxjs/operators';

// --- Interfaces ---

interface RegistrationData {
  username: string;
  email: string;
  password: string;
}

interface RegistrationResponse {
  user_id: string;
  token: string;
}

interface LoginData {
  email: string;
  password: string;
}

export interface LoginResponse {
  user_id: string;
  token: string;
}

export interface ErrorResponse {
  non_field_errors?: string[];
  [key: string]: string[] | undefined;
}

export interface IncomeData {
  id: string;
  budget_amount: string;
  created_at: string;
  user: string;
}

// --- Service ---

@Injectable({
  providedIn: 'root'
})
export class AuthService {

  private _isAuthenticated = new BehaviorSubject<boolean>(this.checkAuthenticationStatus());
  isAuthenticated$ = this._isAuthenticated.asObservable();

  private apiUrl = 'http://localhost:8000'; // <-- Make sure this matches your Django backend

  constructor(private http: HttpClient) {}

  // --- Authentication Helpers ---
  private getAuthHeaders(): HttpHeaders {
    const token = this.getToken();
    return token ? new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Token ${token}`
    }) : new HttpHeaders({ 'Content-Type': 'application/json' });
  }

  private checkAuthenticationStatus(): boolean {
    return this.getToken() !== null;
  }

  getToken(): string | null {
    return localStorage.getItem('authToken');
  }

  getUserId(): string | null {
    return localStorage.getItem('authUserId');
  }

  isAuthenticated(): boolean {
    return this.getToken() !== null;
  }

  logout(): void {
    localStorage.removeItem('authToken');
    localStorage.removeItem('authUserId');
    this._isAuthenticated.next(false);
    console.log('Logged out, token removed.');
  }

  // --- User Registration ---
  register(userData: RegistrationData): Observable<RegistrationResponse | ErrorResponse> {
    return this.http.post<RegistrationResponse | ErrorResponse>(
      `${this.apiUrl}/users/`,
      userData,
      { headers: new HttpHeaders({ 'Content-Type': 'application/json' }) }
    );
  }

  // --- User Login ---
  login(credentials: LoginData): Observable<LoginResponse | ErrorResponse> {
    return this.http.post<LoginResponse | ErrorResponse>(
      `${this.apiUrl}/users/login/`,
      credentials,
      { headers: new HttpHeaders({ 'Content-Type': 'application/json' }) }
    ).pipe(
      tap((response) => {
        if ('token' in response && 'user_id' in response) {
          if (typeof response.token === 'string') localStorage.setItem('authToken', response.token);
          if (typeof response.user_id === 'string') localStorage.setItem('authUserId', response.user_id);
          this._isAuthenticated.next(true);
          console.log('Login successful, token stored.');
        }
      }),
      catchError(error => {
        console.error('Login failed:', error);
        return throwError(() => error);
      })
    );
  }

  // --- Income API ---
  getIncome(): Observable<IncomeData> {
    const headers = this.getAuthHeaders();
    return this.http.get<IncomeData>(`${this.apiUrl}/incomes/`, { headers }).pipe(
      catchError(error => {
        console.error('Error fetching income:', error);
        return throwError(() => new Error('Could not fetch income data.'));
      })
    );
  }

  updateIncome(budgetAmount: number): Observable<IncomeData> {
    const headers = this.getAuthHeaders();
    const userId = this.getUserId();
    if (!userId) return throwError(() => new Error('User not logged in.'));
    const url = `${this.apiUrl}/incomes/${userId}/`;
    const body = { budget_amount: budgetAmount };

    return this.http.put<IncomeData>(url, body, { headers }).pipe(
      tap(response => console.log('Income updated:', response)),
      catchError(error => {
        console.error('Error updating income:', error);
        return throwError(() => error);
      })
    );
  }
}
