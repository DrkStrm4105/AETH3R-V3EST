import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useQuery, useMutation } from "@tanstack/react-query";
import { 
  Building2, Link, Unlink, RefreshCw, Shield, AlertTriangle, 
  CreditCard, Wallet, ArrowRightLeft, CheckCircle2, XCircle
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

interface BankAccount {
  id: string;
  institution: string;
  type: "checking" | "savings" | "investment";
  name: string;
  balance: number;
  currency: string;
  lastSync: number;
  status: "connected" | "pending" | "error";
}

interface FinanceAPI {
  id: string;
  name: string;
  type: "banking" | "crypto" | "trading" | "payment";
  logo: string;
  connected: boolean;
  capabilities: string[];
}

export function BankingIntegration() {
  const [selectedAPI, setSelectedAPI] = useState<string | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<"idle" | "connecting" | "success" | "error">("idle");

  const availableAPIs: FinanceAPI[] = [
    {
      id: "plaid",
      name: "Plaid",
      type: "banking",
      logo: "🏦",
      connected: false,
      capabilities: ["Account linking", "Balance check", "Transaction history", "Identity verification"],
    },
    {
      id: "stripe",
      name: "Stripe",
      type: "payment",
      logo: "💳",
      connected: false,
      capabilities: ["Payments", "Subscriptions", "Invoicing", "Payouts"],
    },
    {
      id: "coinbase",
      name: "Coinbase",
      type: "crypto",
      logo: "₿",
      connected: false,
      capabilities: ["Crypto trading", "Wallet management", "Price data", "Staking"],
    },
    {
      id: "alpaca",
      name: "Alpaca Markets",
      type: "trading",
      logo: "📈",
      connected: false,
      capabilities: ["Stock trading", "Market data", "Paper trading", "Portfolio management"],
    },
    {
      id: "wise",
      name: "Wise (TransferWise)",
      type: "payment",
      logo: "🌍",
      connected: false,
      capabilities: ["International transfers", "Multi-currency accounts", "Exchange rates"],
    },
    {
      id: "yodlee",
      name: "Yodlee",
      type: "banking",
      logo: "🔗",
      connected: false,
      capabilities: ["Account aggregation", "Financial insights", "Expense categorization"],
    },
  ];

  const [connectedAPIs, setConnectedAPIs] = useState<string[]>([]);
  const [accounts, setAccounts] = useState<BankAccount[]>([]);

  const { data: walletStatus } = useQuery({
    queryKey: ["banking-wallet"],
    queryFn: () => fetch("/api/wallet/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 10000,
  });

  const connectMutation = useMutation({
    mutationFn: async (apiId: string) => {
      setConnectionStatus("connecting");
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      if (Math.random() > 0.1) {
        return { success: true, apiId };
      }
      throw new Error("Connection failed");
    },
    onSuccess: (data) => {
      setConnectedAPIs(prev => [...prev, data.apiId]);
      setConnectionStatus("success");
      
      if (data.apiId === "plaid" || data.apiId === "yodlee") {
        setAccounts(prev => [...prev, {
          id: `acc-${Date.now()}`,
          institution: data.apiId === "plaid" ? "Demo Bank" : "Sample Credit Union",
          type: "checking",
          name: "Primary Account",
          balance: 5000 + Math.random() * 10000,
          currency: "USD",
          lastSync: Date.now(),
          status: "connected",
        }]);
      }
      
      setTimeout(() => setConnectionStatus("idle"), 3000);
    },
    onError: () => {
      setConnectionStatus("error");
      setTimeout(() => setConnectionStatus("idle"), 3000);
    },
  });

  const disconnectAPI = (apiId: string) => {
    setConnectedAPIs(prev => prev.filter(id => id !== apiId));
    setAccounts(prev => prev.filter(acc => !acc.id.includes(apiId)));
  };

  const typeColors: Record<string, string> = {
    banking: "bg-blue-900/30 border-blue-700 text-blue-400",
    crypto: "bg-orange-900/30 border-orange-700 text-orange-400",
    trading: "bg-green-900/30 border-green-700 text-green-400",
    payment: "bg-purple-900/30 border-purple-700 text-purple-400",
  };

  return (
    <motion.div 
      className="bg-gray-900/90 rounded-lg border border-yellow-800/50 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="banking-integration"
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Building2 className="w-5 h-5 text-yellow-400" />
          <span className="text-lg font-bold text-yellow-400">BANKING & FINANCE APIs</span>
        </div>
        <Badge variant="outline" className="border-yellow-700 text-yellow-400">
          <Shield className="w-3 h-3 mr-1" />
          Secure
        </Badge>
      </div>

      <Tabs defaultValue="connect" className="space-y-4">
        <TabsList className="bg-gray-800 border border-gray-700">
          <TabsTrigger value="connect" className="data-[state=active]:bg-yellow-900" data-testid="tab-connect">
            <Link className="w-4 h-4 mr-2" />
            Connect
          </TabsTrigger>
          <TabsTrigger value="accounts" className="data-[state=active]:bg-yellow-900" data-testid="tab-accounts">
            <Wallet className="w-4 h-4 mr-2" />
            Accounts
          </TabsTrigger>
          <TabsTrigger value="bridge" className="data-[state=active]:bg-yellow-900" data-testid="tab-bridge">
            <ArrowRightLeft className="w-4 h-4 mr-2" />
            Bridge
          </TabsTrigger>
        </TabsList>

        <TabsContent value="connect">
          <div className="grid grid-cols-2 gap-3">
            {availableAPIs.map(api => {
              const isConnected = connectedAPIs.includes(api.id);
              return (
                <Card 
                  key={api.id}
                  className={`${typeColors[api.type]} border transition-all cursor-pointer hover:scale-[1.02]`}
                  onClick={() => setSelectedAPI(api.id)}
                  data-testid={`card-api-${api.id}`}
                >
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <span className="text-2xl">{api.logo}</span>
                        <div>
                          <div className="font-bold text-sm">{api.name}</div>
                          <div className="text-xs opacity-70">{api.type}</div>
                        </div>
                      </div>
                      {isConnected ? (
                        <CheckCircle2 className="w-5 h-5 text-green-400" />
                      ) : (
                        <XCircle className="w-5 h-5 text-gray-500" />
                      )}
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {api.capabilities.slice(0, 2).map(cap => (
                        <span key={cap} className="text-xs bg-black/30 px-1.5 py-0.5 rounded">
                          {cap}
                        </span>
                      ))}
                    </div>
                    <Button
                      size="sm"
                      variant={isConnected ? "destructive" : "default"}
                      onClick={(e) => {
                        e.stopPropagation();
                        if (isConnected) {
                          disconnectAPI(api.id);
                        } else {
                          connectMutation.mutate(api.id);
                        }
                      }}
                      disabled={connectionStatus === "connecting"}
                      className="w-full mt-2 h-7"
                      data-testid={`btn-${isConnected ? 'disconnect' : 'connect'}-${api.id}`}
                    >
                      {connectionStatus === "connecting" && !isConnected ? (
                        <RefreshCw className="w-3 h-3 mr-1 animate-spin" />
                      ) : isConnected ? (
                        <Unlink className="w-3 h-3 mr-1" />
                      ) : (
                        <Link className="w-3 h-3 mr-1" />
                      )}
                      {isConnected ? "Disconnect" : "Connect"}
                    </Button>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          <AnimatePresence>
            {connectionStatus !== "idle" && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                className={`mt-3 p-3 rounded text-center text-sm ${
                  connectionStatus === "connecting" ? "bg-blue-900/30 text-blue-400" :
                  connectionStatus === "success" ? "bg-green-900/30 text-green-400" :
                  "bg-red-900/30 text-red-400"
                }`}
              >
                {connectionStatus === "connecting" && "Connecting to API..."}
                {connectionStatus === "success" && "Successfully connected!"}
                {connectionStatus === "error" && "Connection failed. Please try again."}
              </motion.div>
            )}
          </AnimatePresence>
        </TabsContent>

        <TabsContent value="accounts">
          {accounts.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <Wallet className="w-12 h-12 mx-auto mb-3 opacity-30" />
              <p>No accounts connected yet</p>
              <p className="text-xs mt-1">Connect a banking API to link your accounts</p>
            </div>
          ) : (
            <div className="space-y-3">
              {accounts.map(account => (
                <Card key={account.id} className="bg-gray-800/50 border-gray-700">
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-bold text-white">{account.name}</div>
                        <div className="text-xs text-gray-400">{account.institution}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold text-green-400">
                          ${account.balance.toLocaleString('en-US', { minimumFractionDigits: 2 })}
                        </div>
                        <div className="text-xs text-gray-500">
                          {new Date(account.lastSync).toLocaleTimeString()}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </TabsContent>

        <TabsContent value="bridge">
          <Card className="bg-gray-800/50 border-gray-700">
            <CardHeader>
              <CardTitle className="text-yellow-400 flex items-center gap-2">
                <ArrowRightLeft className="w-5 h-5" />
                FractalWallet ↔ External Bridge
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-black/30 p-3 rounded">
                  <div className="text-xs text-gray-400 mb-1">FractalWallet</div>
                  <div className="space-y-1">
                    <div className="flex justify-between text-sm">
                      <span className="text-cyan-400">AIR (Æ)</span>
                      <span>{walletStatus?.balances?.AIR?.toFixed(2) || '0.00'}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-red-400">PULSE (♥)</span>
                      <span>{walletStatus?.balances?.PULSE?.toFixed(2) || '0.00'}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-yellow-400">GLOW (✧)</span>
                      <span>{walletStatus?.balances?.GLOW?.toFixed(2) || '0.00'}</span>
                    </div>
                  </div>
                </div>
                <div className="bg-black/30 p-3 rounded">
                  <div className="text-xs text-gray-400 mb-1">External Accounts</div>
                  {accounts.length > 0 ? (
                    <div className="space-y-1">
                      {accounts.slice(0, 3).map(acc => (
                        <div key={acc.id} className="flex justify-between text-sm">
                          <span className="text-green-400 truncate" style={{ maxWidth: '100px' }}>
                            {acc.name}
                          </span>
                          <span>${acc.balance.toFixed(0)}</span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-gray-500 text-sm">No accounts linked</div>
                  )}
                </div>
              </div>

              <div className="mt-4 p-3 bg-yellow-900/20 border border-yellow-800 rounded">
                <div className="flex items-start gap-2">
                  <AlertTriangle className="w-4 h-4 text-yellow-400 mt-0.5" />
                  <div className="text-xs text-yellow-400">
                    <strong>Note:</strong> Bridge operations require API configuration. 
                    Real transactions will require OAuth authentication with your financial provider.
                  </div>
                </div>
              </div>

              <Button 
                className="w-full mt-3 bg-yellow-700 hover:bg-yellow-600" 
                disabled={accounts.length === 0}
                data-testid="btn-sync-all"
              >
                <RefreshCw className="w-4 h-4 mr-2" />
                Sync All Accounts
              </Button>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </motion.div>
  );
}
