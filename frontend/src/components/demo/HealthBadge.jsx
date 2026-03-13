import React, { useEffect, useState } from 'react';
import { checkHealth } from '../../api/chat';

export default function HealthBadge() {
  const [health, setHealth] = useState(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const run = async () => {
      try {
        const data = await checkHealth();
        setHealth(data);
      } catch {
        setHealth(null);
      } finally {
        setChecking(false);
      }
    };
    run();
    const interval = setInterval(run, 30000);
    return () => clearInterval(interval);
  }, []);

  if (checking) {
    return (
      <div className="flex items-center gap-1.5 text-xs text-gray-400">
        <span className="w-2 h-2 rounded-full bg-gray-300 animate-pulse" />
        Checking API...
      </div>
    );
  }

  const isOk = health?.status === 'ok';

  return (
    <div className={`flex items-center gap-1.5 text-xs font-medium ${isOk ? 'text-green-600' : 'text-red-500'}`}>
      <span className={`w-2 h-2 rounded-full ${isOk ? 'bg-green-500' : 'bg-red-500'}`} />
      {isOk ? `API v${health.version} — Connected` : 'API Unreachable'}
    </div>
  );
}
