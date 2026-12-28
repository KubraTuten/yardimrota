package com.yardimrota.app

import android.app.Application
import com.yardimrota.app.data.local.YardimRotaVeritabani
import com.yardimrota.app.data.remote.AgIstemcisi
import com.yardimrota.app.data.remote.ApiServisi
import com.yardimrota.app.data.remote.SahteApiServisi
import com.yardimrota.app.data.repo.KayitDeposu
import com.yardimrota.app.data.repo.OnbellekliVeri
import com.yardimrota.app.rota.SokakAgiDeposu
import com.yardimrota.app.sync.SenkronPlanlayici
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import org.osmdroid.config.Configuration

/**
 * Uygulama genelinde tek örnek nesneler (basit, elle bağımlılık yönetimi).
 * BuildConfig.SAHTE_API true ise sunucu yerine SahteApiServisi kullanılır.
 */
class YardimRotaApp : Application() {

    val veritabani by lazy { YardimRotaVeritabani.olustur(this) }
    val api: ApiServisi by lazy {
        if (BuildConfig.SAHTE_API) SahteApiServisi() else AgIstemcisi.olustur(BuildConfig.API_TABAN_URL)
    }
    val kayitDeposu by lazy {
        KayitDeposu(veritabani.bekleyenKayitDao(), senkronuTetikle = { SenkronPlanlayici.planla(this) })
    }
    val veri by lazy { OnbellekliVeri(api, veritabani.onbellekDao()) }
    val senaryoId: String get() = BuildConfig.SENARYO_ID

    /** İnternetsiz rota için telefondaki sokak ağı (#95). */
    val sokakAgi by lazy { SokakAgiDeposu(api, filesDir) }
    private val kapsam = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    override fun onCreate() {
        super.onCreate()
        // OpenStreetMap karo sunucuları kimliği belli bir User-Agent ister.
        Configuration.getInstance().userAgentValue = packageName
        // İnternet varken sokak ağını indir ya da güncelle; yoksa bir sonraki açılışta yeniden denenir.
        kapsam.launch { sokakAgi.guncelle() }
    }
}
