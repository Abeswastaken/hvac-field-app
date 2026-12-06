package fieldapp.app

import android.app.Application
import fieldapp.app.data.FieldDb
import fieldapp.app.data.Library
import fieldapp.app.data.Repo
import fieldapp.app.data.Settings

class FieldApp : Application() {
    lateinit var repo: Repo
        private set

    override fun onCreate() {
        super.onCreate()
        repo = Repo(this, FieldDb.create(this), Library(this), Settings(this))
    }
}
