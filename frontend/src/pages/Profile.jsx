import { useAuth } from "../context/AuthContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card"
import { User, Mail, Shield, CheckCircle } from "lucide-react"

export const Profile = () => {
  const { user } = useAuth()

  if (!user) {
    return (
      <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-slate-50 px-4 py-12">
        <Card className="w-full max-w-md">
          <CardContent className="pt-6">
            <p className="text-center text-slate-600">Loading...</p>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] bg-slate-50 px-4 py-12">
      <div className="container mx-auto max-w-4xl">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-slate-900">Profile</h1>
          <p className="text-slate-600 mt-2">Manage your account information</p>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          {/* User Information Card */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <User className="h-5 w-5" />
                <span>User Information</span>
              </CardTitle>
              <CardDescription>Your personal details</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium text-slate-600">Username</label>
                <p className="text-lg font-medium text-slate-900">{user.username}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-600">Email</label>
                <div className="flex items-center space-x-2">
                  <Mail className="h-4 w-4 text-slate-400" />
                  <p className="text-lg font-medium text-slate-900">{user.email}</p>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-600">User ID</label>
                <p className="text-lg font-medium text-slate-900">#{user.id}</p>
              </div>
            </CardContent>
          </Card>

          {/* Account Status Card */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Shield className="h-5 w-5" />
                <span>Account Status</span>
              </CardTitle>
              <CardDescription>Your account details</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium text-slate-600">Role</label>
                <div className="mt-1 ml-2 inline-flex items-center rounded-full bg-slate-100 px-3 py-1">
                  <span className="text-sm font-medium capitalize text-slate-900">
                    {user.role}
                  </span>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-600">Account Status</label>
                <div className="flex items-center space-x-2 mt-1">
                  <CheckCircle className="h-5 w-5 text-green-500" />
                  <span className="text-lg font-medium text-slate-900">
                    {user.is_active ? "Active" : "Inactive"}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
