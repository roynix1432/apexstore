import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { ArrowRight, Lock, Mail, ShieldAlert } from 'lucide-react';

interface LoginPageProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const LoginPage: React.FC<LoginPageProps> = ({ onNavigate }) => {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;
    setIsLoading(true);
    const success = await login(email, password);
    setIsLoading(false);
    if (success) {
      onNavigate('home');
    }
  };

  const handleQuickDemoLogin = async (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
    setIsLoading(true);
    const success = await login(demoEmail, demoPass);
    setIsLoading(false);
    if (success) {
      if (demoEmail.includes('admin')) {
        onNavigate('admin');
      } else {
        onNavigate('home');
      }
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

        {/* Quick Demo Credentials Panel */}
        <div className="pt-4 border-t border-slate-100 space-y-2">
          <p className="text-[11px] font-bold text-slate-400 uppercase tracking-wider text-center">
            Quick 1-Click Demo Login
          </p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => handleQuickDemoLogin('customer@apexstore.com', 'Customer@123')}
              className="p-2 text-left bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-lg text-xs transition-colors"
            >
              <span className="font-bold text-slate-900 block">Customer Account</span>
              <span className="text-[10px] text-slate-500">Rohan Sharma</span>
            </button>
            <button
              type="button"
              onClick={() => handleQuickDemoLogin('admin@apexstore.com', 'Admin@123')}
              className="p-2 text-left bg-amber-50/60 hover:bg-amber-100/60 border border-amber-200 rounded-lg text-xs transition-colors"
            >
              <span className="font-bold text-amber-900 block">Admin Console</span>
              <span className="text-[10px] text-amber-700">Full Dashboard</span>
            </button>
          </div>
        </div>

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
