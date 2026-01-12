import { Link } from "react-router-dom"
import { useAuth } from "../context/AuthContext"
import { Button } from "../components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card"
import { BookOpen, Users, Award, ArrowRight } from "lucide-react"

export const Home = () => {
  const { user } = useAuth()

  return (
    <div className="min-h-[calc(100vh-4rem)] from-slate-50 to-white">
      {/* Hero Section */}
      <div className="container mx-auto px-4 py-16">
        <div className="text-center max-w-3xl mx-auto">
          <h1 className="text-5xl font-bold text-slate-900 mb-6">
            Welcome to WikiSmart Edu
          </h1>
          <p className="text-xl text-slate-600 mb-8">
            Your gateway to knowledge and learning. Join our community and start your educational journey today.
          </p>
          {!user && (
            <div className="flex gap-4 justify-center">
              <Link to="/register">
                <Button size="lg" className="flex items-center space-x-2">
                  <span>Get Started</span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link to="/login">
                <Button size="lg" variant="outline">
                  Sign In
                </Button>
              </Link>
            </div>
          )}
          {user && (
            <Link to="/profile" className="flex items-center justify-center">
              <Button size="lg" className="flex items-center space-x-2">
                <span>Go to Profile</span>
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          )}
        </div>
      </div>

      {/* Features Section */}
      <div className="container mx-auto px-4 py-16">
        <h2 className="text-3xl font-bold text-center text-slate-900 mb-12">
          Why Choose WikiSmart Edu?
        </h2>
        <div className="grid gap-6 md:grid-cols-3">
          <Card>
            <CardHeader>
              <div className="rounded-full bg-slate-900 p-3 w-fit mb-4">
                <BookOpen className="h-6 w-6 text-white" />
              </div>
              <CardTitle>Rich Content</CardTitle>
              <CardDescription>
                Access a vast library of educational resources and materials
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-slate-600">
                Explore comprehensive learning materials curated by experts to help you succeed.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="rounded-full bg-slate-900 p-3 w-fit mb-4">
                <Users className="h-6 w-6 text-white" />
              </div>
              <CardTitle>Community</CardTitle>
              <CardDescription>
                Connect with learners and educators worldwide
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-slate-600">
                Join a thriving community of passionate learners and share your knowledge.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="rounded-full bg-slate-900 p-3 w-fit mb-4">
                <Award className="h-6 w-6 text-white" />
              </div>
              <CardTitle>Achievements</CardTitle>
              <CardDescription>
                Track your progress and earn recognition
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-slate-600">
                Monitor your learning journey and celebrate your accomplishments.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
