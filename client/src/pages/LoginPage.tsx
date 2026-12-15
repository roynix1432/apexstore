import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { ArrowRight, Lock, Mail } from 'lucide-react';

interface LoginPageProps {
  params?: Record<string, string>;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const LoginPage: React.FC<LoginPageProps> = ({ params, onNavigate }) => {
  const { login, user } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [justSignedIn, setJustSignedIn] = useState(false);

  useEffect(() => {
    if (!justSignedIn || !user) return;
    if (user.role === 'ADMIN') {
      onNavigate('admin');
    } else {
      onNavigate(params?.redirect || 'home');
    }
  }, [justSignedIn, user, params?.redirect, onNavigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;
    setIsLoading(true);
    const success = await login(email, password);
    setIsLoading(false);
    if (success) {
      setJustSignedIn(true);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <div className="bg-white rounded-2xl border border-slate-200 p-8 shadow-subtle space-y-6">
        <div className="text-center space-y-1">
          <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center font-black mx-auto mb-3">
            ▲
          </div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900">Sign in to ApexStore</h1>
          <p className="text-xs text-slate-500">Universal Commerce & Digital Licenses</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            label="Email Address"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="name@example.com"
            leftIcon={<Mail className="w-4 h-4" />}
          />

          <Input
            label="Password"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4" />}
          />

          <Button
            type="submit"
            variant="primary"
            size="lg"
            isLoading={isLoading}
            className="w-full font-semibold"
            rightIcon={<ArrowRight className="w-4 h-4" />}
          >
            Sign In
          </Button>
        </form>

        <div className="text-center text-xs text-slate-500 pt-2 border-t border-slate-100">
          <span>Don't have an account? </span>
          <button
            onClick={() => onNavigate('register')}
            className="font-bold text-brand-600 hover:text-brand-700 underline"
          >
            Create account
          </button>
        </div>
      </div>
    </div>
  );
};
