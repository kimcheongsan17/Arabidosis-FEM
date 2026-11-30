1

   Abaqus 2023                                  Date 30-Nov-2026   Time 03:46:06
   For use by SEOUL NATIONAL UNIVERSITY under license from Dassault Systemes or its subsidiary.

                                                                                 
                                                                                 
 STEP    1     INCREMENT     1     STEP TIME    0.00    


                        S T E P       1     D Y N A M I C   A N A L Y S I S - I M P L I C I T  I N T E G R A T I O N


                                                                                          

          DYNAMIC APPLICATION PACKED SCHEME IS                 QUASI-STATIC        
          BACKWARD EULER (BWE) TIME INTEGRATOR IS USED

     AUTOMATIC TIME CONTROL WITH -
          A SUGGESTED INITIAL TIME INCREMENT OF                1.000E-03
          AND A TOTAL TIME PERIOD OF                            1.00    
          THE MINIMUM TIME INCREMENT ALLOWED IS                1.000E-08
          THE MAXIMUM TIME INCREMENT ALLOWED IS                 1.00    

          THE HALF-INCREMENT RESIDUALS WILL NOT BE CALCULATED

          INITIAL ACCELERATIONS WILL NOT BE CALCULATED
          AGGRESSIVE   TIME INCREMENTATION IS USED
          STEP AMPLITUDE IS                                    RAMP

 CONVERGENCE TOLERANCE PARAMETERS FOR FORCE    
     CRITERION FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR DISP.    CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE FORCE     NORM                      0.250    
     ALTERNATE CRIT. FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO FORCE     RELATIVE TO TIME AVRG. FORCE         1.000E-05
     CRITERION FOR RESIDUAL FORCE     WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR DISP.    CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL FORCE     FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO FORCE     REL. TO TIME AVRG. MAX. FORCE        1.000E-05
     CRITERION FOR ZERO DISP.    RELATIVE TO CHARACTERISTIC LENGTH     1.000E-08

 CONVERGENCE TOLERANCE PARAMETERS FOR MOMENT   
     CRITERION FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR ROTATION CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE MOMENT    NORM                      2.000E-02
     ALTERNATE CRIT. FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO MOMENT    RELATIVE TO TIME AVRG. MOMENT        1.000E-05
     CRITERION FOR RESIDUAL MOMENT    WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR ROTATION CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL MOMENT    FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO MOMENT    REL. TO TIME AVRG. MAX. MOMENT       1.000E-05

     VOLUMETRIC STRAIN COMPATIBILITY TOLERANCE FOR HYBRID SOLIDS       1.000E-05
     AXIAL STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS             1.000E-05
     TRANS. SHEAR STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS      1.000E-05
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P>P0          5.000E-03
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P=0.0         0.100    
     CONTACT FORCE ERROR TOLERANCE FOR CONVERT SDI=YES                 1.00    
     DISPLACEMENT COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS           1.000E-05
     ROTATION COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS               1.000E-05

 *** INDICATES USE OF NON-DEFAULT CONVERGENCE TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

 EQUILIBRIUM WILL BE CHECKED FOR SEVERE DISCONTINUITY ITERATIONS

 TIME INCREMENTATION CONTROL PARAMETERS:
     FIRST EQUILIBRIUM ITERATION FOR CONSECUTIVE DIVERGENCE CHECK              4
     EQUILIBRIUM ITERATION AT WHICH LOG. CONVERGENCE RATE CHECK BEGINS         8
     EQUILIBRIUM ITERATION AFTER WHICH ALTERNATE RESIDUAL IS USED              9
     MAXIMUM EQUILIBRIUM ITERATIONS ALLOWED                                   16
     EQUILIBRIUM ITERATION COUNT FOR CUT-BACK IN NEXT INCREMENT               10
     MAXIMUM EQUILIB. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      4
     MAXIMUM ITERATIONS FOR SEVERE DISCONTINUITIES                            50
     MAXIMUM ATTEMPTS ALLOWED IN AN INCREMENT                                  5
     MAXIMUM DISCON. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      50
     MAXIMUM CONTACT AUGMENTATIONS FOR *SURFACE BEHAVIOR,AUGMENTED LAGRANGE   50
     CUT-BACK FACTOR AFTER DIVERGENCE                                 0.2500    
     CUT-BACK FACTOR FOR TOO SLOW CONVERGENCE                         0.5000    
     CUT-BACK FACTOR AFTER TOO MANY EQUILIBRIUM ITERATIONS            0.7500    
     CUT-BACK FACTOR AFTER TOO MANY SEVERE DISCONTINUITY ITERATIONS   0.2500    
     CUT-BACK FACTOR AFTER PROBLEMS IN ELEMENT ASSEMBLY               0.2500    
     INCREASE FACTOR AFTER TWO INCREMENTS THAT CONVERGE QUICKLY        1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED                       1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DYNAMICS)            1.250    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DIFFUSION)           2.000    
     MINIMUM TIME INCREMENT RATIO FOR EXTRAPOLATION TO OCCUR          0.1000    
     MAX. RATIO OF TIME INCREMENT TO STABILITY LIMIT                   1.000    
     FRACTION OF STABILITY LIMIT FOR NEW TIME INCREMENT               0.9500    
     TIME INCREMENT INCREASE FACTOR BEFORE A TIME POINT                1.000    
     GLOBAL STABILIZATION CONTROL IS NOT USED

          PRINT OF INCREMENT NUMBER, TIME, ETC., EVERY    1  INCREMENTS

 LINE SEARCH TOLERANCE PARAMETERS:
 *** MAXIMUM NUMBER OF ZERO-FINDING ITERATIONS                                 5
     MAXIMUM CORRECTION SCALE FACTOR                                    1.00    
     MINIMUM CORRECTION SCALE FACTOR                                   1.000E-04
     RESIDUAL REDUCTION FACTOR TO END LINE SEARCHING                   0.250    
     RATIO OF NEW TO OLD SCALE FACTORS TO END LINE SEARCHING           0.100    

 *** INDICATES USE OF NON-DEFAULT LINE SEARCH TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

     THE MAXIMUM NUMBER OF INCREMENTS IN THIS STEP IS                     300

          LARGE DISPLACEMENT THEORY WILL BE USED

          UNSYMMETRIC MATRIX STORAGE AND SOLUTION WILL BE USED

     LINEAR EXTRAPOLATION WILL BE USED

     CHARACTERISTIC ELEMENT LENGTH      4.91    

     DETAILS REGARDING ACTUAL SOLUTION WAVEFRONT REQUESTED

     DETAILED OUTPUT OF DIAGNOSTICS TO DATABASE REQUESTED

     PRINT OF INCREMENT NUMBER, TIME, ETC., TO THE MESSAGE FILE EVERY     1  INCREMENTS

     ELEMENT OPERATIONS WILL BE CARRIED OUT IN PARALLEL USING   2 THREADS ON 1 DOMAIN

     PARALLEL CONTACT TRACKING ENABLED


     COLLECTING MODEL CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS

     COLLECTING STEP CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS


  INCREMENT     1 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
     INITIAL ELEMENT LOAD BALANCE
            DOMAIN    1     THREAD    NUMBER OF ELEMENTS
                              1            716
                              2            832

 ***WARNING: THERE ARE 2 UNCONNECTED REGIONS IN THE MODEL.

 ***NOTE: SFM TYPE SURFACE ELEMENTS USED TO DEFINE CONTACT SURFACES NOT PART OF 
          A RIGID BODY MAY INCREASE THE NUMBER OR UNCONNECTED REGIONS REPORTED.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.375e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       11.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.318E+04   AT NODE        188   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.117E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.117E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     5.885E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.511E-03   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.171E-03   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     6.171E-03   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      2.428E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.684E-02   AT NODE        118   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.470E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.331E-02   AT NODE       1317   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     0.182       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.277E-04   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -6.058E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.951E-03   AT NODE       1328   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      2.430E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.017E-04   AT NODE        226   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.470E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.154E-04   AT NODE       1202   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -7.441E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.181       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.765E-06   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -6.061E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.371E-05   AT NODE       1077   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -7.264E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  1.000E-03
 STEP TIME COMPLETED       1.000E-03,  TOTAL TIME COMPLETED        1.000E-03


  INCREMENT     2 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.502e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.118       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             4.687E-05   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.377E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -9.298E-04   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -5.311E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.01       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.257E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.834E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.271E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    5.938E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.500E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  2.000E-03
 STEP TIME COMPLETED       2.000E-03,  TOTAL TIME COMPLETED        2.000E-03


  INCREMENT     3 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.500E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.502e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.207       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.469E-04   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.404E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.611E-03   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.652E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.72       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.647E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -8.355E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.957E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.741E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.250E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.500E-03,  FRACTION OF STEP COMPLETED  3.500E-03
 STEP TIME COMPLETED       3.500E-03,  TOTAL TIME COMPLETED        3.500E-03


  INCREMENT     4 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.250E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.502e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.341       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             6.873E-04   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.768E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.385E-03   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -7.913E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      2.78       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.368E-04   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.170E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     8.367E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.502e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.341       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.225E-06   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.781E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.291E-04   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      2.78       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.738E-07   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.173E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.189E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    3.375E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.250E-03,  FRACTION OF STEP COMPLETED  5.750E-03
 STEP TIME COMPLETED       5.750E-03,  TOTAL TIME COMPLETED        5.750E-03


  INCREMENT     5 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.375E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.541       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.179E-03   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.462E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -7.100E-03   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      4.33       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.043E-04   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.582E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.769E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.541       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.081E-05   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.500E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.833E-04   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      4.34       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            8.419E-07   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.592E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.571E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    5.063E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.375E-03,  FRACTION OF STEP COMPLETED  9.125E-03
 STEP TIME COMPLETED       9.125E-03,  TOTAL TIME COMPLETED        9.125E-03


  INCREMENT     6 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.063E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.842       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.206E-02   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.412E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.354E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      6.66       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.662E-03   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.056E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.413E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.843       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.519E-05   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.511E-02   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.020E-03   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -6.361E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      6.66       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.614E-06   AT NODE       1048   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.081E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.536E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -5.514E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    7.594E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.063E-03,  FRACTION OF STEP COMPLETED  1.419E-02
 STEP TIME COMPLETED       1.419E-02,  TOTAL TIME COMPLETED        1.419E-02


  INCREMENT     7 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  7.594E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.30       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -9.78       AT NODE        226   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.104       AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.429E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      11.7       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.907E-03   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.519E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     6.212E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.30       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             4.361E-04   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.106       AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.521E-03   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -6.025E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      10.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.843E-05   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.580E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.120E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -2.298E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.139E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  7.594E-03,  FRACTION OF STEP COMPLETED  2.178E-02
 STEP TIME COMPLETED       2.178E-02,  TOTAL TIME COMPLETED        2.178E-02


  INCREMENT     8 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.139E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.98       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.113       AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.123       AT NODE       1174   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.965E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      15.2       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.222E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.870E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.032E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.98       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.931E-03   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.124       AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.462E-03   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      15.2       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.027E-04   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.998E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.291E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       1.98       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             4.695E-07   AT NODE        699   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.125       AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.386E-05   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      15.2       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -9.350E-07   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.999E-02   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.255E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    1.709E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.139E-02,  FRACTION OF STEP COMPLETED  3.317E-02
 STEP TIME COMPLETED       3.317E-02,  TOTAL TIME COMPLETED        3.317E-02


  INCREMENT     9 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.709E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       3.00       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.251       AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.169       AT NODE       1174   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.777E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      22.7       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.449E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.034E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.534E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       3.00       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             6.238E-03   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.171       AT NODE       1174   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.013E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      22.7       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.767E-04   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.245E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.329E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       3.00       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.490E-06   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.171       AT NODE       1174   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.389E-04   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      22.7       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.652E-06   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.248E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.095E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    2.563E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.709E-02,  FRACTION OF STEP COMPLETED  5.026E-02
 STEP TIME COMPLETED       5.026E-02,  TOTAL TIME COMPLETED        5.026E-02


  INCREMENT    10 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.563E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       4.54       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.431       AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.234       AT NODE       1299   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -7.406E-02   AT NODE        700   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      33.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.804E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.078E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.008E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       4.53       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.434E-02   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.237       AT NODE       1299   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.582E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      33.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.315E-04   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.396E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.561E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       4.53       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             9.329E-06   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.237       AT NODE       1299   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.727E-04   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      33.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -9.575E-06   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.403E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -8.365E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    3.844E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.563E-02,  FRACTION OF STEP COMPLETED  7.589E-02
 STEP TIME COMPLETED       7.589E-02,  TOTAL TIME COMPLETED        7.589E-02


  INCREMENT    11 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.844E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       6.83       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.577       AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.327       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        8.541E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      50.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.697E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.016E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.313E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       6.83       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.393E-02   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.330       AT NODE       1299   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.093E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      50.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.609E-03   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.427E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.658E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       6.83       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.885E-05   AT NODE       1047   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.330       AT NODE       1299   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.341E-04   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      50.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.775E-05   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.436E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.083E-04   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    5.767E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.844E-02,  FRACTION OF STEP COMPLETED  0.114    
 STEP TIME COMPLETED       0.114    ,  TOTAL TIME COMPLETED        0.114    


  INCREMENT    12 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.767E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       10.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.616       AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.464       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        9.200E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      75.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.021E-02   AT NODE       1047   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.949E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.365E-02   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       10.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.003E-02   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.468       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.390E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      75.6       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.021E-03   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.416E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.291E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       10.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.628E-05   AT NODE       1047   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.468       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.612E-04   AT NODE        701   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      75.6       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.734E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.423E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.169E-05   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    8.650E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.767E-02,  FRACTION OF STEP COMPLETED  0.172    
 STEP TIME COMPLETED       0.172    ,  TOTAL TIME COMPLETED        0.172    


  INCREMENT    13 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  8.650E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       15.7       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.009E+03   AT NODE        118   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.669       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        9.071E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      235.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.263E-02   AT NODE       1047   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.961E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.338E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       15.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.942E-02   AT NODE        699   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.675       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.422E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      113.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.928E-03   AT NODE        699   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.441E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.289E-03   AT NODE        703   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       15.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.948E-05   AT NODE        199   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.675       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.472E-04   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      113.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.533E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.445E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.377E-05   AT NODE        698   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.130    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  8.650E-02,  FRACTION OF STEP COMPLETED  0.258    
 STEP TIME COMPLETED       0.258    ,  TOTAL TIME COMPLETED        0.258    


  INCREMENT    14 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.130    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       23.1       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.675       AT NODE        819   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.985       AT NODE        819   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        8.521E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      169.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -7.115E-02   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.093E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.255E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       23.1       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.754E-02   AT NODE        819   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.990       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.243E-02   AT NODE       1334   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      169.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.825E-03   AT NODE        199   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.562E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.236E-03   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       23.1       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.021E-04   AT NODE        213   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.990       AT NODE        820   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.743E-05   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      169.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.828E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.564E-02   AT NODE        697   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.800E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.195    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.130    ,  FRACTION OF STEP COMPLETED  0.388    
 STEP TIME COMPLETED       0.388    ,  TOTAL TIME COMPLETED        0.388    


  INCREMENT    15 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.195    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       34.8       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.729       AT NODE        913   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.48       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        8.677E-02   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      255.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -9.408E-02   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.595E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.108E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       34.8       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.502E-02   AT NODE        819   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.48       AT NODE        819   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.996E-02   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      254.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.260E-03   AT NODE        199   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.903E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.045E-03   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       34.8       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.059E-04   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.48       AT NODE        819   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.178E-05   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      254.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.688E-05   AT NODE       1047   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.904E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.209E-05   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.292    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.195    ,  FRACTION OF STEP COMPLETED  0.583    
 STEP TIME COMPLETED       0.583    ,  TOTAL TIME COMPLETED        0.583    


  INCREMENT    16 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.292    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       52.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -1.05       AT NODE        191   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.25       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.101       AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      385.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -0.107       AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.652E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.951E-02   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       52.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.110       AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.25       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.844E-02   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      384.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.741E-03   AT NODE        199   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.918E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.738E-03   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       52.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.203E-03   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.25       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.643E-05   AT NODE        922   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      384.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.397E-05   AT NODE        926   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.918E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     6.147E-06   AT NODE        818   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       52.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.927E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.25       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.079E-06   AT NODE        732   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      384.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.274E-06   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.918E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.914E-07   AT NODE        818   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.292    ,  FRACTION OF STEP COMPLETED  0.875    
 STEP TIME COMPLETED       0.875    ,  TOTAL TIME COMPLETED        0.875    


  INCREMENT    17 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.125    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       60.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.499       AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.989       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.551E-02   AT NODE        736   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      451.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.405E-02   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.869E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.286E-03   AT NODE       1047   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       60.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.271E-02   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.989       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.003E-03   AT NODE        132   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      451.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.092E-04   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.881E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.667E-04   AT NODE        704   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       60.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.996E-03   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.989       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.043E-05   AT NODE        735   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      451.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.374E-06   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.881E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.133E-06   AT NODE       1110   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4065
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.503e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       60.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.736E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.989       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        5.342E-07   AT NODE        734   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      451.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.430E-07   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.881E-02   AT NODE        922   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     6.057E-08   AT NODE       1110   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.125    ,  FRACTION OF STEP COMPLETED   1.00    
 STEP TIME COMPLETED        1.00    ,  TOTAL TIME COMPLETED         1.00    

     RESTART INFORMATION WRITTEN IN STEP   1  AFTER INCREMENT    17


          THE ANALYSIS HAS BEEN COMPLETED



     ANALYSIS SUMMARY:
     TOTAL OF         17  INCREMENTS
                       0  CUTBACKS IN AUTOMATIC INCREMENTATION
                      45  ITERATIONS INCLUDING CONTACT ITERATIONS IF PRESENT
                      45  PASSES THROUGH THE EQUATION SOLVER OF WHICH 
                      45  INVOLVE MATRIX DECOMPOSITION, INCLUDING
                       0  DECOMPOSITION(S) OF THE MASS MATRIX
                       1  REORDERING OF EQUATIONS TO MINIMIZE WAVEFRONT
                       0  ADDITIONAL RESIDUAL EVALUATIONS FOR LINE SEARCHES
                       0  ADDITIONAL OPERATOR EVALUATIONS FOR LINE SEARCHES
                       5  WARNING MESSAGES DURING USER INPUT PROCESSING
                       1  WARNING MESSAGES DURING ANALYSIS
                       0  ANALYSIS WARNINGS ARE NUMERICAL PROBLEM MESSAGES
                       0  ANALYSIS WARNINGS ARE NEGATIVE EIGENVALUE MESSAGES
                       0  ERROR MESSAGES



     JOB TIME SUMMARY
       USER TIME (SEC)      =      8.8    
       SYSTEM TIME (SEC)    =     0.70    
       TOTAL CPU TIME (SEC) =      9.5    
       WALLCLOCK TIME (SEC) =            7
       MEMORY PEAK (GB)     =            0
